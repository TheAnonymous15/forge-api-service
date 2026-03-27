# -*- coding: utf-8 -*-
"""
API Service - Security Views (Stateless Forwarder)
==================================================
Forwards all security requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.forwarder import forward_request


class APIKeyViewSet(viewsets.ViewSet):
    """
    API Key ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List API keys."""
        return forward_request(request, '/api/v1/security/api-keys/')

    def create(self, request):
        """Create API key."""
        return forward_request(request, '/api/v1/security/api-keys/')

    def retrieve(self, request, pk=None):
        """Get API key detail."""
        return forward_request(request, f'/api/v1/security/api-keys/{pk}/')

    def destroy(self, request, pk=None):
        """Revoke API key."""
        return forward_request(request, f'/api/v1/security/api-keys/{pk}/')

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoke API key."""
        return forward_request(request, f'/api/v1/security/api-keys/{pk}/revoke/')

    @action(detail=True, methods=['post'])
    def rotate(self, request, pk=None):
        """Rotate API key."""
        return forward_request(request, f'/api/v1/security/api-keys/{pk}/rotate/')


class SecurityEventViewSet(viewsets.ViewSet):
    """
    Security Event ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List security events."""
        return forward_request(request, '/api/v1/security/events/')

    def retrieve(self, request, pk=None):
        """Get security event detail."""
        return forward_request(request, f'/api/v1/security/events/{pk}/')

    @action(detail=True, methods=['post'])
    def resolve(self, request, pk=None):
        """Resolve security event."""
        return forward_request(request, f'/api/v1/security/events/{pk}/resolve/')

    @action(detail=True, methods=['post'])
    def flag(self, request, pk=None):
        """Flag security event."""
        return forward_request(request, f'/api/v1/security/events/{pk}/flag/')

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get security events summary."""
        return forward_request(request, '/api/v1/security/events/summary/')


class ConsentRecordViewSet(viewsets.ViewSet):
    """
    Consent Record ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List consent records."""
        return forward_request(request, '/api/v1/security/consent/')

    def create(self, request):
        """Create consent record."""
        return forward_request(request, '/api/v1/security/consent/')

    def retrieve(self, request, pk=None):
        """Get consent record detail."""
        return forward_request(request, f'/api/v1/security/consent/{pk}/')

    @action(detail=False, methods=['get'])
    def my_consents(self, request):
        """Get current user's consent records."""
        return forward_request(request, '/api/v1/security/consent/my-consents/')

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoke consent."""
        return forward_request(request, f'/api/v1/security/consent/{pk}/revoke/')


class BlockedIPViewSet(viewsets.ViewSet):
    """
    Blocked IP ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List blocked IPs."""
        return forward_request(request, '/api/v1/security/blocked-ips/')

    def create(self, request):
        """Block IP."""
        return forward_request(request, '/api/v1/security/blocked-ips/')

    def retrieve(self, request, pk=None):
        """Get blocked IP detail."""
        return forward_request(request, f'/api/v1/security/blocked-ips/{pk}/')

    def destroy(self, request, pk=None):
        """Unblock IP."""
        return forward_request(request, f'/api/v1/security/blocked-ips/{pk}/')

    @action(detail=True, methods=['post'])
    def unblock(self, request, pk=None):
        """Unblock IP."""
        return forward_request(request, f'/api/v1/security/blocked-ips/{pk}/unblock/')

    @action(detail=False, methods=['get'])
    def check(self, request):
        """Check if IP is blocked."""
        return forward_request(request, '/api/v1/security/blocked-ips/check/')

