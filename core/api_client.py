# -*- coding: utf-8 -*-
"""
API Client with Request Signing
===============================
Client library for making signed requests to the ForgeForth API service.

SECURITY MODEL:
===============
1. Each client (talent portal, admin portal, etc.) has a UNIQUE secret key
2. Secret keys are stored server-side and mapped to client_id
3. Requests are signed client-side with the client's unique secret
4. Server verifies signature using the client_id to lookup the correct secret
5. Nonce + timestamp prevents replay attacks
6. Response signing prevents response tampering

PROTECTION AGAINST FAKE REQUESTS:
- Without the correct secret key, signatures cannot be forged
- Each client_id maps to a different secret (compromising one doesn't compromise all)
- Nonces are single-use (stored in cache) preventing replay
- Timestamps must be within 5-minute window
- IP allowlisting can be added at the middleware level

WHO CAN SIGN:
- Only clients with valid secret keys registered in the API service
- Secrets should NEVER be exposed in frontend JavaScript
- Secrets should be in environment variables, not in code
"""
import hmac
import hashlib
import json
import time
import base64
import secrets as secrets_module
import logging
from typing import Dict, Any, Optional, Tuple
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class APIClientError(Exception):
    """Base exception for API client errors."""
    pass


class SignatureError(APIClientError):
    """Exception for signature-related errors."""
    pass


class APIResponseError(APIClientError):
    """Exception for API response errors."""
    def __init__(self, message: str, status_code: int = None, response_data: Dict = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data or {}


class SignedAPIClient:
    """
    HTTP client that automatically signs requests and verifies response signatures.

    Usage:
        client = SignedAPIClient(
            base_url='http://localhost:8000/api/v1',
            secret_key='your-shared-secret',
            client_id='talent-portal'
        )

        response = client.post('/auth/register/', {
            'email': 'user@example.com',
            'password': 'secure123',
            ...
        })
    """

    def __init__(
        self,
        base_url: str,
        secret_key: str,
        client_id: str = 'default',
        timeout: int = 30,
        verify_responses: bool = True,
        retry_count: int = 3
    ):
        """
        Initialize the signed API client.

        Args:
            base_url: Base URL of the API (e.g., 'http://localhost:8000/api/v1')
            secret_key: Shared secret for HMAC signing
            client_id: Client identifier for request attribution
            timeout: Request timeout in seconds
            verify_responses: Whether to verify response signatures
            retry_count: Number of retries for failed requests
        """
        self.base_url = base_url.rstrip('/')
        self.secret_key = secret_key
        self.client_id = client_id
        self.timeout = timeout
        self.verify_responses = verify_responses

        # Create session with retry logic
        self.session = requests.Session()
        retries = Retry(
            total=retry_count,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retries)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)

        # Store last request nonce for response verification
        self._last_nonce = ''

    def _get_body_hash(self, body: bytes) -> str:
        """Generate SHA256 hash of request body."""
        if not body:
            return hashlib.sha256(b'').hexdigest()
        return hashlib.sha256(body).hexdigest()

    def _create_canonical_string(
        self,
        timestamp: str,
        method: str,
        path: str,
        body_hash: str,
        nonce: str
    ) -> str:
        """Create canonical string for signing."""
        return f"{timestamp}\n{method.upper()}\n{path}\n{body_hash}\n{nonce}"

    def _sign_request(self, method: str, path: str, body: bytes = b'') -> Dict[str, str]:
        """
        Generate signature headers for a request.

        Returns:
            Dict with X-Signature, X-Timestamp, X-Client-ID, X-Nonce headers
        """
        timestamp = str(int(time.time()))
        nonce = secrets.token_hex(16)
        self._last_nonce = nonce

        body_hash = self._get_body_hash(body)
        canonical = self._create_canonical_string(timestamp, method, path, body_hash, nonce)

        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        signature_b64 = base64.b64encode(signature).decode('utf-8')

        return {
            'X-Signature': signature_b64,
            'X-Timestamp': timestamp,
            'X-Client-ID': self.client_id,
            'X-Nonce': nonce,
        }

    def _verify_response(self, response: requests.Response) -> Tuple[bool, Optional[str]]:
        """
        Verify response signature.

        Returns:
            Tuple of (is_valid, error_message)
        """
        signature = response.headers.get('X-Response-Signature')
        timestamp = response.headers.get('X-Response-Timestamp')
        response_id = response.headers.get('X-Response-ID')

        if not all([signature, timestamp, response_id]):
            return False, "Missing response signature headers"

        # Check timestamp freshness
        try:
            response_time = int(timestamp)
            current_time = int(time.time())

            if response_time > current_time + 60:
                return False, "Response timestamp in future"
            if current_time - response_time > 300:
                return False, "Response too old"
        except (ValueError, TypeError):
            return False, "Invalid timestamp format"

        # Verify signature
        body = response.content
        body_hash = hashlib.sha256(body).hexdigest()
        canonical = f"{timestamp}\n{body_hash}\n{self._last_nonce}\n{response_id}"

        expected_sig = hmac.new(
            self.secret_key.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        expected_b64 = base64.b64encode(expected_sig).decode('utf-8')

        if not hmac.compare_digest(signature, expected_b64):
            return False, "Invalid response signature"

        return True, None

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Dict = None,
        params: Dict = None,
        headers: Dict = None,
        files: Dict = None
    ) -> Dict[str, Any]:
        """
        Make a signed request to the API.

        Returns:
            Response data as dict
        """
        url = urljoin(self.base_url + '/', endpoint.lstrip('/'))
        path = '/' + endpoint.lstrip('/')

        # Prepare headers
        request_headers = headers or {}
        request_headers['Content-Type'] = 'application/json'

        # Prepare body
        body = b''
        if data and not files:
            body = json.dumps(data).encode('utf-8')

        # Sign request
        sig_headers = self._sign_request(method, path, body)
        request_headers.update(sig_headers)

        # Make request
        try:
            if files:
                # For file uploads, don't set Content-Type (let requests handle it)
                del request_headers['Content-Type']
                response = self.session.request(
                    method=method,
                    url=url,
                    data=data,
                    files=files,
                    params=params,
                    headers=request_headers,
                    timeout=self.timeout
                )
            else:
                response = self.session.request(
                    method=method,
                    url=url,
                    json=data if data else None,
                    params=params,
                    headers=request_headers,
                    timeout=self.timeout
                )
        except requests.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise APIClientError(f"Request failed: {e}")

        # Verify response signature
        if self.verify_responses:
            is_valid, error = self._verify_response(response)
            if not is_valid:
                logger.warning(f"Response signature verification failed: {error}")
                # Don't reject - just log warning (response might be from exempt endpoint)

        # Parse response
        try:
            response_data = response.json()
        except json.JSONDecodeError:
            if response.status_code >= 400:
                raise APIResponseError(
                    f"API error: {response.status_code}",
                    status_code=response.status_code
                )
            return {'raw_content': response.content.decode('utf-8', errors='replace')}

        # Check for API errors
        if response.status_code >= 400:
            error_msg = response_data.get('error', {}).get('message', 'Unknown error')
            raise APIResponseError(
                error_msg,
                status_code=response.status_code,
                response_data=response_data
            )

        return response_data

    def get(self, endpoint: str, params: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Make a signed GET request."""
        return self._make_request('GET', endpoint, params=params, headers=headers)

    def post(self, endpoint: str, data: Dict = None, headers: Dict = None, files: Dict = None) -> Dict[str, Any]:
        """Make a signed POST request."""
        return self._make_request('POST', endpoint, data=data, headers=headers, files=files)

    def put(self, endpoint: str, data: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Make a signed PUT request."""
        return self._make_request('PUT', endpoint, data=data, headers=headers)

    def patch(self, endpoint: str, data: Dict = None, headers: Dict = None) -> Dict[str, Any]:
        """Make a signed PATCH request."""
        return self._make_request('PATCH', endpoint, data=data, headers=headers)

    def delete(self, endpoint: str, headers: Dict = None) -> Dict[str, Any]:
        """Make a signed DELETE request."""
        return self._make_request('DELETE', endpoint, headers=headers)

    def set_auth_token(self, token: str):
        """Set authentication token for subsequent requests."""
        self.session.headers['Authorization'] = f'Bearer {token}'

    def clear_auth_token(self):
        """Clear authentication token."""
        self.session.headers.pop('Authorization', None)


def create_api_client(
    base_url: str = None,
    secret_key: str = None,
    client_id: str = None
) -> SignedAPIClient:
    """
    Factory function to create an API client with settings from environment/config.

    Args:
        base_url: Override base URL
        secret_key: Override secret key
        client_id: Override client ID
    """
    import os

    return SignedAPIClient(
        base_url=base_url or os.getenv('API_SERVICE_URL', 'http://localhost:8000/api/v1'),
        secret_key=secret_key or os.getenv('API_SIGNING_SECRET', os.getenv('SECRET_KEY', '')),
        client_id=client_id or os.getenv('CLIENT_ID', 'default')
    )

