# -*- coding: utf-8 -*-
"""
ForgeForth Africa - Data Layer Client
=====================================
HTTP client for communicating with the data layer service.
All data operations are delegated to the data layer.
"""
import hmac
import hashlib
import json
import time
import logging
from typing import Optional, Dict, Any, Tuple
from urllib.parse import urljoin

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger('api_service.data_layer')


class DataLayerException(Exception):
    """Exception raised when data layer request fails."""
    def __init__(self, message: str, status_code: int = 500, details: Optional[Dict] = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class DataLayerClient:
    """
    HTTP client for the Data Layer microservice.

    All data operations (users, profiles, organizations, etc.)
    are delegated to this service.
    """

    def __init__(self):
        self.base_url = settings.DATA_LAYER_URL
        self.api_key = settings.DATA_LAYER_API_KEY
        self.signing_key = settings.DATA_LAYER_SIGNING_KEY
        self.timeout = getattr(settings, 'DATA_LAYER_TIMEOUT', 30)
        self.session = requests.Session()

        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'X-Service-ID': 'api-service',
            'X-API-Key': self.api_key,
        })

    def _sign_request(self, method: str, path: str, body: str, timestamp: str) -> str:
        """Sign request using HMAC-SHA256."""
        message = f"{method}|{path}|{body}|{timestamp}"
        signature = hmac.new(
            self.signing_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _verify_response(self, response_body: str, signature: str, timestamp: str) -> bool:
        """Verify response signature."""
        message = f"RESPONSE|{response_body}|{timestamp}"
        expected_signature = hmac.new(
            self.signing_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected_signature, signature)

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        files: Optional[Dict] = None,
    ) -> Tuple[Dict, int]:
        """
        Make a signed request to the data layer.

        Returns:
            Tuple of (response_data, status_code)
        """
        url = urljoin(self.base_url, endpoint)
        timestamp = str(int(time.time()))

        # Prepare body
        body = json.dumps(data) if data else ''

        # Sign the request
        signature = self._sign_request(method, endpoint, body, timestamp)

        # Add signing headers
        headers = {
            'X-Request-Timestamp': timestamp,
            'X-Request-Signature': signature,
        }

        try:
            if method == 'GET':
                response = self.session.get(
                    url, params=params, headers=headers, timeout=self.timeout
                )
            elif method == 'POST':
                if files:
                    response = self.session.post(
                        url, data=data, files=files, headers=headers, timeout=self.timeout
                    )
                else:
                    response = self.session.post(
                        url, json=data, headers=headers, timeout=self.timeout
                    )
            elif method == 'PUT':
                response = self.session.put(
                    url, json=data, headers=headers, timeout=self.timeout
                )
            elif method == 'PATCH':
                response = self.session.patch(
                    url, json=data, headers=headers, timeout=self.timeout
                )
            elif method == 'DELETE':
                response = self.session.delete(
                    url, headers=headers, timeout=self.timeout
                )
            else:
                raise DataLayerException(f"Unsupported HTTP method: {method}")

            # Parse response
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                response_data = {'raw': response.text}

            # Verify response signature if provided
            response_signature = response.headers.get('X-Response-Signature')
            response_timestamp = response.headers.get('X-Response-Timestamp')

            if response_signature and response_timestamp:
                if not self._verify_response(response.text, response_signature, response_timestamp):
                    logger.warning(f"Response signature verification failed for {endpoint}")

            # Log the request
            logger.debug(f"Data Layer {method} {endpoint} -> {response.status_code}")

            return response_data, response.status_code

        except requests.exceptions.Timeout:
            logger.error(f"Data layer request timeout: {method} {endpoint}")
            raise DataLayerException("Data layer service timeout", 504)
        except requests.exceptions.ConnectionError:
            logger.error(f"Data layer connection error: {method} {endpoint}")
            raise DataLayerException("Data layer service unavailable", 503)
        except requests.exceptions.RequestException as e:
            logger.error(f"Data layer request error: {method} {endpoint} - {e}")
            raise DataLayerException(f"Data layer request failed: {str(e)}", 500)

    # =====================
    # User Operations
    # =====================

    def create_user(self, user_data: Dict) -> Tuple[Dict, int]:
        """Create a new user."""
        return self._make_request('POST', '/api/v1/users/', data=user_data)

    def get_user(self, user_id: str) -> Tuple[Dict, int]:
        """Get user by ID."""
        return self._make_request('GET', f'/api/v1/users/{user_id}/')

    def get_user_by_email(self, email: str) -> Tuple[Dict, int]:
        """Get user by email."""
        return self._make_request('GET', '/api/v1/users/', params={'email': email})

    def update_user(self, user_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update user data."""
        return self._make_request('PATCH', f'/api/v1/users/{user_id}/', data=data)

    def delete_user(self, user_id: str) -> Tuple[Dict, int]:
        """Delete a user."""
        return self._make_request('DELETE', f'/api/v1/users/{user_id}/')

    def list_users(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List users with optional filters."""
        return self._make_request('GET', '/api/v1/users/', params=params)

    def login_user(self, credentials: Dict) -> Tuple[Dict, int]:
        """Authenticate user."""
        return self._make_request('POST', '/api/v1/users/login/', data=credentials)

    def verify_email(self, token: str, user_id: str) -> Tuple[Dict, int]:
        """Verify user email."""
        return self._make_request('POST', '/api/v1/users/verify_email/', data={
            'token': token,
            'user_id': user_id
        })

    def request_password_reset(self, email: str) -> Tuple[Dict, int]:
        """Request password reset."""
        return self._make_request('POST', '/api/v1/users/forgot_password/', data={
            'email': email
        })

    def reset_password(self, token: str, new_password: str) -> Tuple[Dict, int]:
        """Reset password with token."""
        return self._make_request('POST', '/api/v1/users/reset_password/', data={
            'token': token,
            'new_password': new_password
        })

    def change_password(self, user_id: str, old_password: str, new_password: str) -> Tuple[Dict, int]:
        """Change user password."""
        return self._make_request('POST', f'/api/v1/users/{user_id}/change_password/', data={
            'old_password': old_password,
            'new_password': new_password
        })

    def check_email_exists(self, email: str) -> Tuple[Dict, int]:
        """Check if email is already registered."""
        return self._make_request('POST', '/api/v1/users/check_email/', data={'email': email})

    def check_phone_exists(self, phone: str) -> Tuple[Dict, int]:
        """Check if phone is already registered."""
        return self._make_request('POST', '/api/v1/users/check_phone/', data={'phone_number': phone})

    def create_verification_token(self, user_id: str) -> Tuple[Dict, int]:
        """Create a new verification token for user."""
        return self._make_request('POST', f'/api/v1/users/{user_id}/create_verification_token/', data={})

    # =====================
    # Profile Operations
    # =====================

    def create_profile(self, profile_data: Dict) -> Tuple[Dict, int]:
        """Create a talent profile."""
        return self._make_request('POST', '/api/v1/profiles/', data=profile_data)

    def get_profile(self, profile_id: str) -> Tuple[Dict, int]:
        """Get profile by ID."""
        return self._make_request('GET', f'/api/v1/profiles/{profile_id}/')

    def get_profile_by_user(self, user_id: str) -> Tuple[Dict, int]:
        """Get profile by user ID."""
        return self._make_request('GET', '/api/v1/profiles/', params={'user_id': user_id})

    def update_profile(self, profile_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update profile data."""
        return self._make_request('PATCH', f'/api/v1/profiles/{profile_id}/', data=data)

    def list_profiles(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List profiles with optional filters."""
        return self._make_request('GET', '/api/v1/profiles/', params=params)

    # =====================
    # Organization Operations
    # =====================

    def create_organization(self, org_data: Dict) -> Tuple[Dict, int]:
        """Create an organization."""
        return self._make_request('POST', '/api/v1/organizations/', data=org_data)

    def get_organization(self, org_id: str) -> Tuple[Dict, int]:
        """Get organization by ID."""
        return self._make_request('GET', f'/api/v1/organizations/{org_id}/')

    def update_organization(self, org_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update organization data."""
        return self._make_request('PATCH', f'/api/v1/organizations/{org_id}/', data=data)

    def list_organizations(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List organizations with optional filters."""
        return self._make_request('GET', '/api/v1/organizations/', params=params)

    # =====================
    # Opportunity Operations
    # =====================

    def create_opportunity(self, opp_data: Dict) -> Tuple[Dict, int]:
        """Create an opportunity."""
        return self._make_request('POST', '/api/v1/opportunities/', data=opp_data)

    def get_opportunity(self, opp_id: str) -> Tuple[Dict, int]:
        """Get opportunity by ID."""
        return self._make_request('GET', f'/api/v1/opportunities/{opp_id}/')

    def update_opportunity(self, opp_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update opportunity data."""
        return self._make_request('PATCH', f'/api/v1/opportunities/{opp_id}/', data=data)

    def list_opportunities(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List opportunities with optional filters."""
        return self._make_request('GET', '/api/v1/opportunities/', params=params)

    # =====================
    # Application Operations
    # =====================

    def create_application(self, app_data: Dict) -> Tuple[Dict, int]:
        """Create an application."""
        return self._make_request('POST', '/api/v1/applications/', data=app_data)

    def get_application(self, app_id: str) -> Tuple[Dict, int]:
        """Get application by ID."""
        return self._make_request('GET', f'/api/v1/applications/{app_id}/')

    def update_application(self, app_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update application data."""
        return self._make_request('PATCH', f'/api/v1/applications/{app_id}/', data=data)

    def list_applications(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List applications with optional filters."""
        return self._make_request('GET', '/api/v1/applications/', params=params)

    # =====================
    # Token Operations
    # =====================

    def create_verification_token(self, user_id: str) -> Tuple[Dict, int]:
        """Create email verification token."""
        return self._make_request('POST', '/api/v1/tokens/verification/', data={
            'user_id': user_id
        })

    def validate_verification_token(self, token: str) -> Tuple[Dict, int]:
        """Validate email verification token."""
        return self._make_request('POST', '/api/v1/tokens/verification/validate/', data={
            'token': token
        })

    def create_password_reset_token(self, user_id: str) -> Tuple[Dict, int]:
        """Create password reset token."""
        return self._make_request('POST', '/api/v1/tokens/password-reset/', data={
            'user_id': user_id
        })

    def validate_password_reset_token(self, token: str) -> Tuple[Dict, int]:
        """Validate password reset token."""
        return self._make_request('POST', '/api/v1/tokens/password-reset/validate/', data={
            'token': token
        })

    # =====================
    # Audit Operations
    # =====================

    def log_audit_event(self, event_data: Dict) -> Tuple[Dict, int]:
        """Log an audit event."""
        return self._make_request('POST', '/api/v1/audit/', data=event_data)

    def list_audit_logs(self, params: Optional[Dict] = None) -> Tuple[Dict, int]:
        """List audit logs with optional filters."""
        return self._make_request('GET', '/api/v1/audit/', params=params)

    # =====================
    # Health Check
    # =====================

    def health_check(self) -> Tuple[Dict, int]:
        """Check data layer health."""
        return self._make_request('GET', '/health/')


# Singleton instance
_data_layer_client: Optional[DataLayerClient] = None


def get_data_layer_client() -> DataLayerClient:
    """Get the data layer client singleton."""
    global _data_layer_client
    if _data_layer_client is None:
        _data_layer_client = DataLayerClient()
    return _data_layer_client

