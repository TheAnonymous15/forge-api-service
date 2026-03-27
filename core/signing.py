# -*- coding: utf-8 -*-
"""
Request/Response Signing Service
================================
Implements HMAC-based request and response signing for secure API communication.

SECURITY FLOW:
==============
1. Client sends request with: X-Signature, X-Timestamp, X-Nonce, X-Client-ID
2. Server looks up the SECRET KEY for that specific client_id
3. Server verifies signature using CLIENT'S UNIQUE secret (not a shared secret)
4. If valid, request proceeds; if invalid, request is REJECTED
5. Response is signed with server's key so client can verify it came from real server

WHY THIS IS SECURE:
- Each client has a DIFFERENT secret key
- Secret keys are stored SERVER-SIDE only
- Client must know their specific secret to sign requests
- Attacker cannot sign requests without stealing a specific client's secret
- Compromising one client doesn't compromise others
- Nonces prevent replay attacks
- Timestamps prevent delayed replay
"""
import hmac
import hashlib
import json
import time
import base64
import logging
from typing import Dict, Any, Optional, Tuple

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger('api_service')


class SigningError(Exception):
    """Exception raised for signing/verification errors."""
    pass


class RequestSigner:
    """
    Handles request signing and verification.

    IMPORTANT: Uses PER-CLIENT secrets, not a shared secret.
    Each client_id maps to a unique secret key stored server-side.

    Signing Algorithm:
    1. Create a canonical string from: timestamp + method + path + body_hash + nonce
    2. Look up the SECRET for the specific client_id
    3. Sign with HMAC-SHA256 using that client's unique secret
    4. Base64 encode the signature

    Required Headers for signed requests:
    - X-Signature: Base64 encoded HMAC signature
    - X-Timestamp: Unix timestamp (must be within 5 minutes)
    - X-Client-ID: Client identifier for key lookup (CRITICAL - determines which secret)
    - X-Nonce: Unique request identifier (prevents replay attacks)
    """

    # Signature validity window (5 minutes)
    TIMESTAMP_TOLERANCE = 300

    # Nonce cache TTL (10 minutes to cover clock skew)
    NONCE_TTL = 600

    def __init__(self):
        """Initialize the signer."""
        # Import here to avoid circular imports
        from .client_keys import get_key_manager
        self.key_manager = get_key_manager()

    def _get_secret_for_client(self, client_id: str) -> Optional[str]:
        """Get the unique secret key for a specific client."""
        return self.key_manager.get_secret_for_client(client_id)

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

    def sign_request(
        self,
        method: str,
        path: str,
        body: bytes = b'',
        client_id: str = 'default',
        secret_key: str = None
    ) -> Dict[str, str]:
        """
        Sign a request and return headers to include.

        Args:
            method: HTTP method
            path: Request path
            body: Request body bytes
            client_id: Client identifier
            secret_key: Override secret (for client-side use)

        Returns:
            Dict with X-Signature, X-Timestamp, X-Client-ID, X-Nonce headers
        """
        import secrets

        # Use provided secret or look up from key manager
        key = secret_key or self._get_secret_for_client(client_id)
        if not key:
            raise SigningError(f"No secret key found for client: {client_id}")

        timestamp = str(int(time.time()))
        nonce = secrets.token_hex(16)
        body_hash = self._get_body_hash(body)

        canonical = self._create_canonical_string(timestamp, method, path, body_hash, nonce)

        signature = hmac.new(
            key.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        signature_b64 = base64.b64encode(signature).decode('utf-8')

        return {
            'X-Signature': signature_b64,
            'X-Timestamp': timestamp,
            'X-Client-ID': client_id,
            'X-Nonce': nonce,
        }

    def verify_request(
        self,
        signature: str,
        timestamp: str,
        nonce: str,
        method: str,
        path: str,
        body: bytes = b'',
        client_id: str = 'default'
    ) -> Tuple[bool, Optional[str]]:
        """
        Verify a signed request.

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check timestamp freshness
        try:
            request_time = int(timestamp)
            current_time = int(time.time())

            if abs(current_time - request_time) > self.TIMESTAMP_TOLERANCE:
                return False, "Request timestamp expired or invalid"
        except (ValueError, TypeError):
            return False, "Invalid timestamp format"

        # Check nonce hasn't been used (replay protection)
        nonce_key = f"api_nonce:{nonce}"
        if cache.get(nonce_key):
            return False, "Duplicate request detected (nonce reuse)"

        # Store nonce to prevent replay
        cache.set(nonce_key, True, self.NONCE_TTL)

        # CRITICAL: Get the SECRET KEY for THIS SPECIFIC CLIENT
        # This is what prevents fake requests - attacker must know
        # the unique secret for the client_id they're impersonating
        client_secret = self._get_secret_for_client(client_id)
        if not client_secret:
            return False, f"Unknown or inactive client: {client_id}"

        # Recreate canonical string
        body_hash = self._get_body_hash(body)
        canonical = self._create_canonical_string(timestamp, method, path, body_hash, nonce)

        # Calculate expected signature using CLIENT'S UNIQUE SECRET
        expected_sig = hmac.new(
            client_secret.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        expected_b64 = base64.b64encode(expected_sig).decode('utf-8')

        # Constant-time comparison to prevent timing attacks
        if not hmac.compare_digest(signature, expected_b64):
            logger.warning(f"Invalid signature from client {client_id}")
            return False, "Invalid signature"

        logger.debug(f"Valid signature verified for client {client_id}")
        return True, None


class ResponseSigner:
    """
    Handles response signing.

    All API responses include:
    - X-Response-Signature: HMAC signature of response body
    - X-Response-Timestamp: Server timestamp
    - X-Response-ID: Unique response identifier
    """

    def __init__(self, secret_key: str = None):
        """Initialize with secret key."""
        self.secret_key = secret_key or getattr(settings, 'API_SIGNING_SECRET', settings.SECRET_KEY)

    def sign_response(self, body: bytes, request_nonce: str = '') -> Dict[str, str]:
        """
        Sign a response body.

        Args:
            body: Response body bytes
            request_nonce: Original request nonce (for correlation)

        Returns:
            Dict with signature headers
        """
        import secrets

        timestamp = str(int(time.time()))
        response_id = secrets.token_hex(16)

        # Include request nonce in signature for request-response binding
        body_hash = hashlib.sha256(body).hexdigest()
        canonical = f"{timestamp}\n{body_hash}\n{request_nonce}\n{response_id}"

        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        signature_b64 = base64.b64encode(signature).decode('utf-8')

        return {
            'X-Response-Signature': signature_b64,
            'X-Response-Timestamp': timestamp,
            'X-Response-ID': response_id,
        }

    def verify_response(
        self,
        signature: str,
        timestamp: str,
        response_id: str,
        body: bytes,
        request_nonce: str = ''
    ) -> Tuple[bool, Optional[str]]:
        """
        Verify a signed response (for client-side verification).

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check timestamp freshness (responses should be recent)
        try:
            response_time = int(timestamp)
            current_time = int(time.time())

            # Response should not be from the future or too old
            if response_time > current_time + 60:  # Allow 60s clock skew
                return False, "Response timestamp in future"
            if current_time - response_time > 300:  # 5 minute max age
                return False, "Response too old"
        except (ValueError, TypeError):
            return False, "Invalid timestamp format"

        # Recreate canonical string
        body_hash = hashlib.sha256(body).hexdigest()
        canonical = f"{timestamp}\n{body_hash}\n{request_nonce}\n{response_id}"

        # Calculate expected signature
        expected_sig = hmac.new(
            self.secret_key.encode('utf-8'),
            canonical.encode('utf-8'),
            hashlib.sha256
        ).digest()

        expected_b64 = base64.b64encode(expected_sig).decode('utf-8')

        # Constant-time comparison
        if not hmac.compare_digest(signature, expected_b64):
            return False, "Invalid response signature"

        return True, None


# Singleton instances
_request_signer = None
_response_signer = None


def get_request_signer() -> RequestSigner:
    """Get or create RequestSigner singleton."""
    global _request_signer
    if _request_signer is None:
        _request_signer = RequestSigner()
    return _request_signer


def get_response_signer() -> ResponseSigner:
    """Get or create ResponseSigner singleton."""
    global _response_signer
    if _response_signer is None:
        _response_signer = ResponseSigner()
    return _response_signer


def create_signed_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create a signed JSON payload.

    Wraps data with signature metadata for transmission.
    """
    import secrets

    signer = get_response_signer()
    timestamp = str(int(time.time()))
    payload_id = secrets.token_hex(16)

    # Serialize data deterministically
    body = json.dumps(data, sort_keys=True, separators=(',', ':')).encode('utf-8')
    body_hash = hashlib.sha256(body).hexdigest()

    canonical = f"{timestamp}\n{body_hash}\n{payload_id}"

    signature = hmac.new(
        signer.secret_key.encode('utf-8'),
        canonical.encode('utf-8'),
        hashlib.sha256
    ).digest()

    return {
        'data': data,
        '_signature': {
            'sig': base64.b64encode(signature).decode('utf-8'),
            'ts': timestamp,
            'id': payload_id,
        }
    }


def verify_signed_payload(payload: Dict[str, Any], secret_key: str = None) -> Tuple[bool, Optional[Dict], Optional[str]]:
    """
    Verify a signed payload.

    Returns:
        Tuple of (is_valid, data, error_message)
    """
    if not isinstance(payload, dict):
        return False, None, "Invalid payload format"

    if 'data' not in payload or '_signature' not in payload:
        return False, None, "Missing data or signature"

    sig_info = payload['_signature']
    if not all(k in sig_info for k in ['sig', 'ts', 'id']):
        return False, None, "Incomplete signature metadata"

    secret = secret_key or getattr(settings, 'API_SIGNING_SECRET', settings.SECRET_KEY)

    # Check timestamp
    try:
        sig_time = int(sig_info['ts'])
        current_time = int(time.time())
        if abs(current_time - sig_time) > 300:
            return False, None, "Signature expired"
    except (ValueError, TypeError):
        return False, None, "Invalid timestamp"

    # Verify signature
    body = json.dumps(payload['data'], sort_keys=True, separators=(',', ':')).encode('utf-8')
    body_hash = hashlib.sha256(body).hexdigest()
    canonical = f"{sig_info['ts']}\n{body_hash}\n{sig_info['id']}"

    expected_sig = hmac.new(
        secret.encode('utf-8'),
        canonical.encode('utf-8'),
        hashlib.sha256
    ).digest()

    expected_b64 = base64.b64encode(expected_sig).decode('utf-8')

    if not hmac.compare_digest(sig_info['sig'], expected_b64):
        return False, None, "Invalid signature"

    return True, payload['data'], None

