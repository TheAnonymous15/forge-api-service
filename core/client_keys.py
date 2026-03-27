# -*- coding: utf-8 -*-
"""
Client Key Management
=====================
Manages unique signing keys for each authorized client (portal/service).

SECURITY MODEL:
===============
Since the API service runs as a subdomain (api.forgeforthafrica.com), it should
ONLY be accessed by our internal services. External users should NEVER call
the API directly - they go through the website/portals which then call the API.

PROTECTION LAYERS:
1. IP Whitelisting - Only our hosting server IPs can reach the API
2. Per-client secrets - Each service has a unique signing key
3. Request signing - All requests must be signed with the correct secret
4. Nonce + Timestamp - Prevents replay attacks

Each client has:
- client_id: Unique identifier (e.g., 'talent-portal', 'admin-portal')
- secret_key: Unique HMAC signing key (stored server-side only)
- allowed_ips: IP whitelist (should be your hosting server IPs)
- is_active: Whether client is allowed to make requests
"""
import secrets
import logging
from typing import Dict, Optional, List
from dataclasses import dataclass
from datetime import datetime

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger('api_service')


@dataclass
class ClientCredentials:
    """Represents a registered API client."""
    client_id: str
    secret_key: str
    name: str
    allowed_ips: List[str]
    is_active: bool
    created_at: datetime


class ClientKeyManager:
    """
    Manages client signing keys.

    In production, this should be backed by a database.
    For now, uses settings + environment variables.
    """

    # Cache TTL for client lookups (5 minutes)
    CACHE_TTL = 300

    def __init__(self):
        self._load_clients()

    def _load_clients(self):
        """Load registered clients from settings."""
        # Default clients from environment/settings
        self._clients: Dict[str, ClientCredentials] = {}

        # Load from settings
        registered_clients = getattr(settings, 'REGISTERED_API_CLIENTS', {})

        for client_id, config in registered_clients.items():
            self._clients[client_id] = ClientCredentials(
                client_id=client_id,
                secret_key=config.get('secret_key', ''),
                name=config.get('name', client_id),
                allowed_ips=config.get('allowed_ips', []),
                is_active=config.get('is_active', True),
                created_at=datetime.now()
            )

        # Always include a default client for development
        if 'default' not in self._clients:
            self._clients['default'] = ClientCredentials(
                client_id='default',
                secret_key=getattr(settings, 'API_SIGNING_SECRET', settings.SECRET_KEY),
                name='Default Client',
                allowed_ips=[],
                is_active=True,
                created_at=datetime.now()
            )

    def get_client(self, client_id: str) -> Optional[ClientCredentials]:
        """Get client credentials by ID."""
        # Check cache first
        cache_key = f"api_client:{client_id}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        client = self._clients.get(client_id)
        if client:
            cache.set(cache_key, client, self.CACHE_TTL)

        return client

    def get_secret_for_client(self, client_id: str) -> Optional[str]:
        """Get the signing secret for a client."""
        client = self.get_client(client_id)
        if client and client.is_active:
            return client.secret_key
        return None

    def is_ip_allowed(self, client_id: str, ip_address: str) -> bool:
        """Check if IP is allowed for this client."""
        client = self.get_client(client_id)
        if not client:
            return False

        # Empty allowed_ips means all IPs allowed
        if not client.allowed_ips:
            return True

        return ip_address in client.allowed_ips

    def validate_client(self, client_id: str, ip_address: str = None) -> tuple[bool, str]:
        """
        Validate a client can make requests.

        Returns:
            Tuple of (is_valid, error_message)
        """
        client = self.get_client(client_id)

        if not client:
            return False, f"Unknown client: {client_id}"

        if not client.is_active:
            return False, f"Client {client_id} is disabled"

        if ip_address and client.allowed_ips:
            if not self.is_ip_allowed(client_id, ip_address):
                return False, f"IP {ip_address} not allowed for client {client_id}"

        return True, ""

    def generate_new_secret(self) -> str:
        """Generate a new secure secret key."""
        return secrets.token_urlsafe(32)


# Singleton instance
_key_manager: Optional[ClientKeyManager] = None


def get_key_manager() -> ClientKeyManager:
    """Get or create the ClientKeyManager singleton."""
    global _key_manager
    if _key_manager is None:
        _key_manager = ClientKeyManager()
    return _key_manager

