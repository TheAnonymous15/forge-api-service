# -*- coding: utf-8 -*-
"""
API Service - Communications Views (Stateless Forwarder)
========================================================
Forwards all communications requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from core.forwarder import forward_request
from .serializers import (
    NotificationSerializer,
    NotificationCreateSerializer,
    MessageSerializer,
    MessageCreateSerializer,
    AnnouncementSerializer,
    EmailLogSerializer,
    BlastEmailSerializer,
)


class ForwarderMixin:
    """Mixin to forward requests to Data Layer."""

    def _forward(self, request, path, method='GET', data=None):
        """Helper to forward request to data layer."""
        # Modify request method temporarily if needed
        original_method = request.method
        request._request.method = method
        if data:
            request._full_data = data

        response = forward_request(request, path)

        # Restore original method
        request._request.method = original_method

        return response


class NotificationViewSet(ForwarderMixin, viewsets.ViewSet):
    """
    Notification ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List notifications for user."""
        return forward_request(request, '/api/v1/communications/notifications/')

    def create(self, request):
        """Create a notification."""
        serializer = NotificationCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return forward_request(request, '/api/v1/communications/notifications/')

    def retrieve(self, request, pk=None):
        """Get notification detail."""
        return forward_request(request, f'/api/v1/communications/notifications/{pk}/')

    def destroy(self, request, pk=None):
        """Delete notification."""
        return forward_request(request, f'/api/v1/communications/notifications/{pk}/')

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark notification as read."""
        return forward_request(request, f'/api/v1/communications/notifications/{pk}/mark-read/')

    @action(detail=False, methods=['post'])
    def mark_all_read(self, request):
        """Mark all notifications as read."""
        return forward_request(request, '/api/v1/communications/notifications/mark-all-read/')

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get unread notification count."""
        return forward_request(request, '/api/v1/communications/notifications/unread-count/')


class MessageViewSet(ForwarderMixin, viewsets.ViewSet):
    """
    Message ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List messages."""
        return forward_request(request, '/api/v1/communications/messages/')

    def create(self, request):
        """Send a message."""
        serializer = MessageCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return forward_request(request, '/api/v1/communications/messages/')

    def retrieve(self, request, pk=None):
        """Get message detail."""
        return forward_request(request, f'/api/v1/communications/messages/{pk}/')

    def destroy(self, request, pk=None):
        """Delete message."""
        return forward_request(request, f'/api/v1/communications/messages/{pk}/')

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        """Mark message as read."""
        return forward_request(request, f'/api/v1/communications/messages/{pk}/mark-read/')

    @action(detail=False, methods=['get'])
    def threads(self, request):
        """List message threads."""
        return forward_request(request, '/api/v1/communications/messages/threads/')

    @action(detail=True, methods=['get'])
    def thread(self, request, pk=None):
        """Get thread messages."""
        return forward_request(request, f'/api/v1/communications/messages/{pk}/thread/')


class AnnouncementViewSet(ForwarderMixin, viewsets.ViewSet):
    """
    Announcement ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List announcements."""
        return forward_request(request, '/api/v1/communications/announcements/')

    def create(self, request):
        """Create announcement (admin only)."""
        return forward_request(request, '/api/v1/communications/announcements/')

    def retrieve(self, request, pk=None):
        """Get announcement detail."""
        return forward_request(request, f'/api/v1/communications/announcements/{pk}/')

    def update(self, request, pk=None):
        """Update announcement."""
        return forward_request(request, f'/api/v1/communications/announcements/{pk}/')

    def partial_update(self, request, pk=None):
        """Partial update announcement."""
        return forward_request(request, f'/api/v1/communications/announcements/{pk}/')

    def destroy(self, request, pk=None):
        """Delete announcement."""
        return forward_request(request, f'/api/v1/communications/announcements/{pk}/')

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active announcements."""
        return forward_request(request, '/api/v1/communications/announcements/active/')


class EmailLogViewSet(ForwarderMixin, viewsets.ViewSet):
    """
    Email Log ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List email logs."""
        return forward_request(request, '/api/v1/communications/email-logs/')

    def retrieve(self, request, pk=None):
        """Get email log detail."""
        return forward_request(request, f'/api/v1/communications/email-logs/{pk}/')

    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """Resend email."""
        return forward_request(request, f'/api/v1/communications/email-logs/{pk}/resend/')


class BlastEmailViewSet(ForwarderMixin, viewsets.ViewSet):
    """
    Blast Email ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List blast emails."""
        return forward_request(request, '/api/v1/communications/blast-emails/')

    def create(self, request):
        """Create blast email."""
        return forward_request(request, '/api/v1/communications/blast-emails/')

    def retrieve(self, request, pk=None):
        """Get blast email detail."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/')

    def update(self, request, pk=None):
        """Update blast email."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/')

    def destroy(self, request, pk=None):
        """Delete blast email."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/')

    @action(detail=True, methods=['post'])
    def send(self, request, pk=None):
        """Send blast email."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/send/')

    @action(detail=True, methods=['post'])
    def schedule(self, request, pk=None):
        """Schedule blast email."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/schedule/')

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel scheduled blast email."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/cancel/')

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get blast email statistics."""
        return forward_request(request, f'/api/v1/communications/blast-emails/{pk}/stats/')


# =============================================================================
# Email Verification (moved from authentication)
# =============================================================================

@api_view(['GET', 'POST'])
def verify_email(request):
    """Verify user email address."""
    if request.method == 'GET':
        params = {
            'token': request.query_params.get('token'),
            'uid': request.query_params.get('uid'),
            'ts': request.query_params.get('ts'),
            'sig': request.query_params.get('sig'),
        }
        return forward_request(request, '/api/v1/communications/verify-email/', params=params)
    else:
        return forward_request(request, '/api/v1/communications/verify-email/')


@api_view(['POST'])
def resend_verification(request):
    """Resend email verification link."""
    return forward_request(request, '/api/v1/communications/resend-verification/')


# =============================================================================
# Email Sending
# =============================================================================

@api_view(['POST'])
def send_email(request):
    """Send a single email."""
    return forward_request(request, '/api/v1/communications/send-email/')


@api_view(['POST'])
def send_bulk_email(request):
    """Send bulk emails."""
    return forward_request(request, '/api/v1/communications/send-bulk-email/')

