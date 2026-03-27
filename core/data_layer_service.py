# -*- coding: utf-8 -*-
"""
ForgeForth Africa API Service - Data Layer Service
==================================================
Centralized service for forwarding requests to the Data Layer.
All data operations flow through this service.
"""
import logging
import json
import hashlib
import hmac
import time
import base64
from typing import Dict, Any, Optional
from functools import wraps

import requests
from django.conf import settings
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('api_service.data_layer')


class DataLayerConfig:
    """Configuration for Data Layer connection."""

    URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')
    API_KEY = getattr(settings, 'DATA_LAYER_API_KEY', 'dev-key')
    SIGNING_KEY = getattr(settings, 'DATA_LAYER_SIGNING_KEY', settings.SECRET_KEY)
    TIMEOUT = int(getattr(settings, 'DATA_LAYER_TIMEOUT', 30))
    ENABLED = getattr(settings, 'USE_DATA_LAYER', True)


class DataLayerService:
    """
    Service for communicating with the Data Layer.

    All data operations (CRUD) are forwarded to the Data Layer service.
    Requests and responses are signed for security.
    """

    SERVICE_ID = 'api-service'

    def __init__(self):
        self.base_url = DataLayerConfig.URL
        self.api_key = DataLayerConfig.API_KEY
        self.signing_key = DataLayerConfig.SIGNING_KEY
        self.timeout = DataLayerConfig.TIMEOUT
        self.enabled = DataLayerConfig.ENABLED

    def _sign_request(self, method: str, endpoint: str, body: Optional[dict] = None) -> str:
        """
        Sign a request for the Data Layer.

        Signature = HMAC-SHA256(method + endpoint + timestamp + body_hash)
        """
        timestamp = str(int(time.time()))
        body_str = json.dumps(body, sort_keys=True) if body else ''
        body_hash = hashlib.sha256(body_str.encode()).hexdigest()

        message = f"{method}:{endpoint}:{timestamp}:{body_hash}"
        signature = hmac.new(
            self.signing_key.encode(),
            message.encode(),
            hashlib.sha256
        ).digest()

        return base64.urlsafe_b64encode(
            f"{timestamp}:{signature.hex()}".encode()
        ).decode()

    def _verify_response_signature(self, signature: str, body: dict) -> bool:
        """
        Verify the response signature from Data Layer.
        """
        try:
            decoded = base64.urlsafe_b64decode(signature.encode()).decode()
            timestamp, sig_hex = decoded.split(':')

            # Check timestamp (within 5 minutes)
            if abs(int(time.time()) - int(timestamp)) > 300:
                logger.warning("Response signature timestamp too old")
                return False

            # Verify signature
            body_str = json.dumps(body, sort_keys=True)
            body_hash = hashlib.sha256(body_str.encode()).hexdigest()
            message = f"response:{timestamp}:{body_hash}"

            expected_sig = hmac.new(
                self.signing_key.encode(),
                message.encode(),
                hashlib.sha256
            ).hexdigest()

            return hmac.compare_digest(sig_hex, expected_sig)
        except Exception as e:
            logger.error(f"Response signature verification failed: {e}")
            return False

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[dict] = None,
        params: Optional[dict] = None,
        headers: Optional[dict] = None
    ) -> Dict[str, Any]:
        """
        Make an HTTP request to the Data Layer.
        """
        if not self.enabled:
            logger.warning("Data Layer is disabled - returning mock response")
            return {
                'success': False,
                'error': 'Data Layer is disabled',
                'status_code': 503
            }

        url = f"{self.base_url}{endpoint}"
        signature = self._sign_request(method, endpoint, data)

        request_headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'X-Service-ID': self.SERVICE_ID,
            'X-API-Key': self.api_key,
            'X-Request-Signature': signature,
            'X-Request-Timestamp': str(int(time.time())),
        }

        if headers:
            request_headers.update(headers)

        try:
            logger.debug(f"Data Layer request: {method} {url}")

            if method == 'GET':
                response = requests.get(
                    url, params=params, headers=request_headers, timeout=self.timeout
                )
            elif method == 'POST':
                response = requests.post(
                    url, json=data, headers=request_headers, timeout=self.timeout
                )
            elif method == 'PUT':
                response = requests.put(
                    url, json=data, headers=request_headers, timeout=self.timeout
                )
            elif method == 'PATCH':
                response = requests.patch(
                    url, json=data, headers=request_headers, timeout=self.timeout
                )
            elif method == 'DELETE':
                response = requests.delete(
                    url, headers=request_headers, timeout=self.timeout
                )
            else:
                return {
                    'success': False,
                    'error': f'Unsupported HTTP method: {method}',
                    'status_code': 400
                }

            # Parse response
            try:
                response_data = response.json() if response.content else {}
            except json.JSONDecodeError:
                response_data = {'raw': response.text}

            # Verify response signature (optional in dev)
            response_sig = response.headers.get('X-Response-Signature')
            if response_sig and not self._verify_response_signature(response_sig, response_data):
                logger.warning("Data Layer response signature verification failed")

            logger.debug(f"Data Layer response: {response.status_code}")

            return {
                'success': response.ok,
                'status_code': response.status_code,
                'data': response_data,
                'headers': dict(response.headers)
            }

        except requests.exceptions.ConnectionError as e:
            logger.error(f"Data Layer connection error: {e}")
            return {
                'success': False,
                'error': 'Data layer service unavailable',
                'status_code': 503
            }
        except requests.exceptions.Timeout:
            logger.error(f"Data Layer request timeout after {self.timeout}s")
            return {
                'success': False,
                'error': 'Data layer request timeout',
                'status_code': 504
            }
        except Exception as e:
            logger.error(f"Data Layer request error: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'status_code': 500
            }

    # ==========================================================================
    # HTTP Methods
    # ==========================================================================

    def get(self, endpoint: str, params: Optional[dict] = None) -> Dict[str, Any]:
        """GET request to Data Layer."""
        return self._make_request('GET', endpoint, params=params)

    def post(self, endpoint: str, data: Optional[dict] = None) -> Dict[str, Any]:
        """POST request to Data Layer."""
        return self._make_request('POST', endpoint, data=data)

    def put(self, endpoint: str, data: Optional[dict] = None) -> Dict[str, Any]:
        """PUT request to Data Layer."""
        return self._make_request('PUT', endpoint, data=data)

    def patch(self, endpoint: str, data: Optional[dict] = None) -> Dict[str, Any]:
        """PATCH request to Data Layer."""
        return self._make_request('PATCH', endpoint, data=data)

    def delete(self, endpoint: str) -> Dict[str, Any]:
        """DELETE request to Data Layer."""
        return self._make_request('DELETE', endpoint)

    # ==========================================================================
    # Authentication Endpoints
    # ==========================================================================

    def register_user(self, user_data: dict) -> Dict[str, Any]:
        """
        Register a new user via Data Layer.

        Args:
            user_data: User registration data (email, password, first_name, etc.)
        """
        return self.post('/api/v1/auth/register/', user_data)

    def login_user(self, credentials: dict) -> Dict[str, Any]:
        """
        Authenticate user via Data Layer.

        Args:
            credentials: Login credentials (email, password)
        """
        return self.post('/api/v1/auth/login/', credentials)

    def verify_email(self, token: str, uid: str, timestamp: str, signature: str) -> Dict[str, Any]:
        """
        Verify user email via Data Layer.
        """
        return self.post('/api/v1/auth/verify-email/', {
            'token': token,
            'uid': uid,
            'ts': timestamp,
            'sig': signature
        })

    def reset_password_request(self, email: str) -> Dict[str, Any]:
        """Request password reset."""
        return self.post('/api/v1/auth/password/reset/', {'email': email})

    def reset_password_confirm(self, token: str, password: str) -> Dict[str, Any]:
        """Confirm password reset."""
        return self.post('/api/v1/auth/password/reset/confirm/', {
            'token': token,
            'password': password
        })

    # ==========================================================================
    # User Endpoints
    # ==========================================================================

    def get_user(self, user_id: str) -> Dict[str, Any]:
        """Get user by ID."""
        return self.get(f'/api/v1/users/{user_id}/')

    def get_user_by_email(self, email: str) -> Dict[str, Any]:
        """Get user by email."""
        return self.get('/api/v1/users/by-email/', params={'email': email})

    def update_user(self, user_id: str, data: dict) -> Dict[str, Any]:
        """Update user data."""
        return self.patch(f'/api/v1/users/{user_id}/', data)

    def delete_user(self, user_id: str) -> Dict[str, Any]:
        """Delete user (soft delete)."""
        return self.delete(f'/api/v1/users/{user_id}/')

    # ==========================================================================
    # Profile Endpoints
    # ==========================================================================

    def get_talent_profile(self, user_id: str) -> Dict[str, Any]:
        """Get talent profile."""
        return self.get(f'/api/v1/profiles/talent/{user_id}/')

    def create_talent_profile(self, user_id: str, data: dict) -> Dict[str, Any]:
        """Create talent profile."""
        data['user_id'] = user_id
        return self.post('/api/v1/profiles/talent/', data)

    def update_talent_profile(self, user_id: str, data: dict) -> Dict[str, Any]:
        """Update talent profile."""
        return self.patch(f'/api/v1/profiles/talent/{user_id}/', data)

    # ==========================================================================
    # Organization Endpoints
    # ==========================================================================

    def list_organizations(self, params: Optional[dict] = None) -> Dict[str, Any]:
        """List organizations."""
        return self.get('/api/v1/organizations/', params=params)

    def get_organization(self, org_id: str) -> Dict[str, Any]:
        """Get organization by ID."""
        return self.get(f'/api/v1/organizations/{org_id}/')

    def create_organization(self, data: dict) -> Dict[str, Any]:
        """Create organization."""
        return self.post('/api/v1/organizations/', data)

    def update_organization(self, org_id: str, data: dict) -> Dict[str, Any]:
        """Update organization."""
        return self.patch(f'/api/v1/organizations/{org_id}/', data)

    # ==========================================================================
    # Opportunity Endpoints
    # ==========================================================================

    def list_opportunities(self, params: Optional[dict] = None) -> Dict[str, Any]:
        """List opportunities."""
        return self.get('/api/v1/organizations/opportunities/', params=params)

    def get_opportunity(self, opp_id: str) -> Dict[str, Any]:
        """Get opportunity by ID."""
        return self.get(f'/api/v1/organizations/opportunities/{opp_id}/')

    def create_opportunity(self, data: dict) -> Dict[str, Any]:
        """Create opportunity."""
        return self.post('/api/v1/organizations/opportunities/', data)

    # ==========================================================================
    # Application Endpoints
    # ==========================================================================

    def list_applications(self, user_id: str, params: Optional[dict] = None) -> Dict[str, Any]:
        """List user applications."""
        params = params or {}
        params['user_id'] = user_id
        return self.get('/api/v1/applications/', params=params)

    def get_application(self, app_id: str) -> Dict[str, Any]:
        """Get application by ID."""
        return self.get(f'/api/v1/applications/{app_id}/')

    def create_application(self, data: dict) -> Dict[str, Any]:
        """Create application."""
        return self.post('/api/v1/applications/', data)

    def update_application(self, app_id: str, data: dict) -> Dict[str, Any]:
        """Update application."""
        return self.patch(f'/api/v1/applications/{app_id}/', data)

    def withdraw_application(self, app_id: str) -> Dict[str, Any]:
        """Withdraw application."""
        return self.post(f'/api/v1/applications/{app_id}/withdraw/')

    # ==========================================================================
    # Document Endpoints
    # ==========================================================================

    def list_documents(self, user_id: str) -> Dict[str, Any]:
        """List user documents."""
        return self.get('/api/v1/storage/documents/', params={'user_id': user_id})

    def upload_document(self, data: dict) -> Dict[str, Any]:
        """Upload document metadata."""
        return self.post('/api/v1/storage/documents/', data)

    def delete_document(self, doc_id: str) -> Dict[str, Any]:
        """Delete document."""
        return self.delete(f'/api/v1/storage/documents/{doc_id}/')

    # ==========================================================================
    # Notification Endpoints
    # ==========================================================================

    def list_notifications(self, user_id: str, params: Optional[dict] = None) -> Dict[str, Any]:
        """List user notifications."""
        params = params or {}
        params['user_id'] = user_id
        return self.get('/api/v1/communications/notifications/', params=params)

    def mark_notification_read(self, notification_id: str) -> Dict[str, Any]:
        """Mark notification as read."""
        return self.patch(f'/api/v1/communications/notifications/{notification_id}/', {'is_read': True})


# Singleton instance
data_layer_service = DataLayerService()


def forward_to_data_layer(view_func):
    """
    Decorator to forward view responses through Data Layer validation.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Add data layer service to request
        request.data_layer = data_layer_service
        return view_func(request, *args, **kwargs)
    return wrapper


def handle_data_layer_response(result: Dict[str, Any]) -> Response:
    """
    Convert Data Layer response to DRF Response.
    """
    if result['success']:
        return Response(result.get('data', {}), status=result.get('status_code', 200))
    else:
        return Response(
            {'success': False, 'error': result.get('error', 'Unknown error')},
            status=result.get('status_code', 500)
        )

