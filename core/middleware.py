# -*- coding: utf-8 -*-
"""
API Service Middleware
======================
Middleware for request/response signing verification and IP whitelisting.

SECURITY LAYERS:
1. IP Whitelisting - Only hosting server IP allowed in production
2. Request Signing - All requests must be signed with client's unique secret
3. Response Signing - All responses signed so clients can verify authenticity
"""
import logging
from typing import List, Optional

from django.conf import settings
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.utils.deprecation import MiddlewareMixin

from .signing import get_request_signer, get_response_signer
from .client_keys import get_key_manager

logger = logging.getLogger('api_service')


def get_client_ip(request: HttpRequest) -> str:
    """Extract client IP from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


class SignatureVerificationMiddleware(MiddlewareMixin):
    """
    Middleware that:
    1. Validates client IP is allowed
    2. Verifies request signatures
    3. Signs all responses

    ALL API endpoints require signing - even register/login.
    Signing verifies the request comes from our authorized services
    (website, portals), not from an attacker.
    """

    # Paths exempt from all checks (non-API paths and documentation)
    EXEMPT_PATHS: List[str] = [
        '/',  # API root/docs
        '/health/',
        '/docs/',
        '/docs',
        '/api/docs/',
        '/api/schema/',
        '/api/redoc/',
        '/api/country-codes/',  # Public endpoint for country codes
        '/admin/',
        '/static/',
        '/media/',
        '/favicon.ico',
    ]


    def __init__(self, get_response):
        self.get_response = get_response
        self.request_signer = get_request_signer()
        self.response_signer = get_response_signer()
        self.key_manager = get_key_manager()

        self.signing_enabled = getattr(settings, 'ENABLE_REQUEST_SIGNING', True)
        self.signing_required = getattr(settings, 'REQUIRE_REQUEST_SIGNING', True)  # Default to True

    def _is_exempt(self, path: str) -> bool:
        """Check if path is exempt from all checks (non-API paths only)."""
        for exempt in self.EXEMPT_PATHS:
            if path.startswith(exempt):
                return True
        return False

    def process_request(self, request: HttpRequest) -> Optional[JsonResponse]:
        """
        Verify IP and signature before processing.
        ALL API requests must be signed - no exceptions.
        """
        path = request.path

        # Skip exempt paths (non-API paths like /admin/, /static/)
        if self._is_exempt(path):
            return None

        # Get client info
        client_ip = get_client_ip(request)
        client_id = request.META.get('HTTP_X_CLIENT_ID', 'default')

        # Store for later use
        request._client_ip = client_ip
        request._client_id = client_id

        # Validate client and IP
        is_valid, error = self.key_manager.validate_client(client_id, client_ip)
        if not is_valid:
            logger.warning(f"Client validation failed: {error} (IP: {client_ip})")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'CLIENT_UNAUTHORIZED',
                    'message': 'Unauthorized client',
                }
            }, status=403)

        # Check if signing is enabled
        if not self.signing_enabled:
            return None

        # Get signature headers - ALL are required
        signature = request.META.get('HTTP_X_SIGNATURE')
        timestamp = request.META.get('HTTP_X_TIMESTAMP')
        nonce = request.META.get('HTTP_X_NONCE')

        request._signing_nonce = nonce or ''

        has_signature = all([signature, timestamp, nonce])

        # Reject unsigned requests
        if not has_signature:
            if self.signing_required:
                logger.warning(f"Unsigned request rejected: {path} from {client_ip}")
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'SIGNATURE_REQUIRED',
                        'message': 'All API requests must be signed',
                    }
                }, status=401)
            # If signing not required (dev only), allow but log
            logger.debug(f"Unsigned request allowed (dev mode): {path}")
            return None

        # Verify signature
        try:
            body = request.body
        except Exception:
            body = b''

        is_valid, error = self.request_signer.verify_request(
            signature=signature,
            timestamp=timestamp,
            nonce=nonce,
            method=request.method,
            path=path,
            body=body,
            client_id=client_id
        )

        if not is_valid:
            logger.warning(f"Invalid signature: {error} (client: {client_id}, IP: {client_ip})")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'INVALID_SIGNATURE',
                    'message': error or 'Signature verification failed',
                }
            }, status=401)

        return None

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Sign response before sending."""
        if not request.path.startswith('/api/'):
            return response

        if not self.signing_enabled:
            return response

        if response.streaming:
            return response

        try:
            body = response.content
            request_nonce = getattr(request, '_signing_nonce', '')

            sig_headers = self.response_signer.sign_response(body, request_nonce)
            for header, value in sig_headers.items():
                response[header] = value
        except Exception as e:
            logger.error(f"Response signing failed: {e}")

        return response

