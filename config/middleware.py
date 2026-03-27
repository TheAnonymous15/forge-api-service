# -*- coding: utf-8 -*-
"""
API Service - Request/Response Signing Middleware
=================================================
All requests from frontends (Talent Portal, Partners Portal, Website)
must be signed. All responses back to frontends are signed.

This ensures:
1. Only authorized frontends can make requests
2. Responses haven't been tampered with
"""
import hmac
import hashlib
import time
import json
import logging
import re

from django.conf import settings
from django.http import JsonResponse

logger = logging.getLogger('api_service.security')


class APIServiceSignatureMiddleware:
    """
    Middleware to verify request signatures from frontends and sign responses.

    Incoming requests must include:
    - X-Request-Timestamp: Unix timestamp of the request
    - X-Request-Signature: HMAC-SHA256 signature of the request
    - X-Client-ID: Identifier of the calling frontend (optional but recommended)

    Outgoing responses include:
    - X-Response-Timestamp: Unix timestamp of the response
    - X-Response-Signature: HMAC-SHA256 signature of the response
    """

    # Paths that don't require signing (public endpoints)
    EXEMPT_PATHS = [
        r'^/admin/',
        r'^/health/',
        r'^/api/health/',
        r'^/docs/',
        r'^/api/docs/',
        r'^/api/schema/',
        r'^/api/redoc/',
        r'^/static/',
        r'^/media/',
        r'^/login/$',  # API Service login page
        r'^/logout/$',  # API Service logout page
    ]

    def __init__(self, get_response):
        self.get_response = get_response
        self.signing_key = getattr(settings, 'SIGNING_KEY', None) or settings.SECRET_KEY
        self.max_timestamp_diff = 300  # 5 minutes tolerance
        self.exempt_patterns = [re.compile(p) for p in self.EXEMPT_PATHS]

    def __call__(self, request):
        # Check if path is exempt from signing
        if self._is_exempt(request.path):
            response = self.get_response(request)
            return self._sign_response(response)

        # Check if signing is required
        require_signing = getattr(settings, 'REQUIRE_REQUEST_SIGNING', False)
        enable_signing = getattr(settings, 'ENABLE_REQUEST_SIGNING', True)

        if not enable_signing:
            response = self.get_response(request)
            return self._sign_response(response)

        # In development, allow unsigned requests but log warning
        if settings.DEBUG and not require_signing:
            signature = request.headers.get('X-Request-Signature', '')
            if not signature:
                logger.debug(f"Unsigned request to {request.path} (allowed in dev mode)")
                response = self.get_response(request)
                return self._sign_response(response)

        # Verify signature
        verification_result = self._verify_request(request)
        if verification_result is not None:
            return verification_result

        # Process request
        response = self.get_response(request)

        # Sign response
        return self._sign_response(response)

    def _is_exempt(self, path):
        """Check if path is exempt from signature verification."""
        return any(pattern.match(path) for pattern in self.exempt_patterns)

    def _verify_request(self, request):
        """
        Verify request signature.
        Returns None if valid, JsonResponse if invalid.
        """
        # Get timestamp
        timestamp_str = request.headers.get('X-Request-Timestamp', '')
        if not timestamp_str:
            logger.warning(f"Missing timestamp for request to {request.path}")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'MISSING_TIMESTAMP',
                    'message': 'Request timestamp is required',
                }
            }, status=401)

        # Verify timestamp is recent
        try:
            timestamp = int(timestamp_str)
            current_time = int(time.time())
            if abs(current_time - timestamp) > self.max_timestamp_diff:
                logger.warning(f"Expired timestamp for request to {request.path}: {timestamp}")
                return JsonResponse({
                    'success': False,
                    'error': {
                        'code': 'EXPIRED_TIMESTAMP',
                        'message': 'Request timestamp has expired',
                    }
                }, status=401)
        except (ValueError, TypeError):
            logger.warning(f"Invalid timestamp format: {timestamp_str}")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'INVALID_TIMESTAMP',
                    'message': 'Request timestamp is invalid',
                }
            }, status=401)

        # Get signature
        signature = request.headers.get('X-Request-Signature', '')
        if not signature:
            logger.warning(f"Missing signature for request to {request.path}")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'MISSING_SIGNATURE',
                    'message': 'Request signature is required',
                }
            }, status=401)

        # Calculate expected signature
        method = request.method
        path = request.path
        body = request.body.decode('utf-8') if request.body else ''

        message = f"{method}|{path}|{body}|{timestamp_str}"
        expected_signature = hmac.new(
            self.signing_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        # Verify signature
        if not hmac.compare_digest(expected_signature, signature):
            logger.warning(f"Invalid signature for request to {request.path}")
            return JsonResponse({
                'success': False,
                'error': {
                    'code': 'INVALID_SIGNATURE',
                    'message': 'Request signature verification failed',
                }
            }, status=401)

        # Optional: log client ID for auditing
        client_id = request.headers.get('X-Client-ID', 'unknown')
        logger.debug(f"Verified signed request from {client_id} to {request.path}")

        return None  # Valid

    def _sign_response(self, response):
        """
        Add signature to response headers.
        All responses are signed regardless of request signing status.
        """
        try:
            timestamp = str(int(time.time()))
            
            # Get response body
            if hasattr(response, 'content'):
                response_body = response.content.decode('utf-8') if response.content else ''
            else:
                response_body = ''

            # Create signature
            message = f"RESPONSE|{response_body}|{timestamp}"
            signature = hmac.new(
                self.signing_key.encode('utf-8'),
                message.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()

            # Add headers
            response['X-Response-Timestamp'] = timestamp
            response['X-Response-Signature'] = signature

        except Exception as e:
            logger.error(f"Failed to sign response: {e}")

        return response


def generate_request_signature(method: str, path: str, body: str, timestamp: str, signing_key: str) -> str:
    """
    Utility function to generate request signature.
    Can be used by frontend applications to sign their requests.
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: Request path (e.g., /api/v1/auth/login/)
        body: Request body as string (empty string for GET requests)
        timestamp: Unix timestamp as string
        signing_key: The shared signing key
    
    Returns:
        HMAC-SHA256 signature as hex string
    """
    message = f"{method}|{path}|{body}|{timestamp}"
    return hmac.new(
        signing_key.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


def verify_response_signature(response_body: str, signature: str, timestamp: str, signing_key: str) -> bool:
    """
    Utility function to verify response signature.
    Can be used by frontend applications to verify API responses.
    
    Args:
        response_body: Response body as string
        signature: Signature from X-Response-Signature header
        timestamp: Timestamp from X-Response-Timestamp header
        signing_key: The shared signing key
    
    Returns:
        True if signature is valid, False otherwise
    """
    message = f"RESPONSE|{response_body}|{timestamp}"
    expected_signature = hmac.new(
        signing_key.encode('utf-8'),
        message.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected_signature, signature)

