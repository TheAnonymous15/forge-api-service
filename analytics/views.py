# -*- coding: utf-8 -*-
"""
API Service - Analytics Views (Stateless Forwarder)
===================================================
Forwards all analytics requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.forwarder import forward_request


class PageViewViewSet(viewsets.ViewSet):
    """
    PageView ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List page views."""
        return forward_request(request, '/api/v1/analytics/pageviews/')

    def create(self, request):
        """Create page view."""
        return forward_request(request, '/api/v1/analytics/pageviews/')

    def retrieve(self, request, pk=None):
        """Get page view detail."""
        return forward_request(request, f'/api/v1/analytics/pageviews/{pk}/')

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get page view summary."""
        return forward_request(request, '/api/v1/analytics/pageviews/summary/')

    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending pages."""
        return forward_request(request, '/api/v1/analytics/pageviews/trending/')


class UserEventViewSet(viewsets.ViewSet):
    """
    UserEvent ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List user events."""
        return forward_request(request, '/api/v1/analytics/events/')

    def create(self, request):
        """Create user event."""
        return forward_request(request, '/api/v1/analytics/events/')

    def retrieve(self, request, pk=None):
        """Get user event detail."""
        return forward_request(request, f'/api/v1/analytics/events/{pk}/')

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get event summary."""
        return forward_request(request, '/api/v1/analytics/events/summary/')

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get events by type."""
        return forward_request(request, '/api/v1/analytics/events/by-type/')


class PlatformMetricViewSet(viewsets.ViewSet):
    """
    PlatformMetric ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List platform metrics."""
        return forward_request(request, '/api/v1/analytics/metrics/')

    def retrieve(self, request, pk=None):
        """Get metric detail."""
        return forward_request(request, f'/api/v1/analytics/metrics/{pk}/')

    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current platform metrics."""
        return forward_request(request, '/api/v1/analytics/metrics/current/')

    @action(detail=False, methods=['get'])
    def historical(self, request):
        """Get historical metrics."""
        return forward_request(request, '/api/v1/analytics/metrics/historical/')

    @action(detail=False, methods=['post'])
    def snapshot(self, request):
        """Create metrics snapshot."""
        return forward_request(request, '/api/v1/analytics/metrics/snapshot/')


class ReportViewSet(viewsets.ViewSet):
    """
    Report ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List reports."""
        return forward_request(request, '/api/v1/analytics/reports/')

    def create(self, request):
        """Create report."""
        return forward_request(request, '/api/v1/analytics/reports/')

    def retrieve(self, request, pk=None):
        """Get report detail."""
        return forward_request(request, f'/api/v1/analytics/reports/{pk}/')

    def destroy(self, request, pk=None):
        """Delete report."""
        return forward_request(request, f'/api/v1/analytics/reports/{pk}/')

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        """Generate report."""
        return forward_request(request, f'/api/v1/analytics/reports/{pk}/generate/')

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download report."""
        return forward_request(request, f'/api/v1/analytics/reports/{pk}/download/')

    @action(detail=False, methods=['get'])
    def templates(self, request):
        """Get report templates."""
        return forward_request(request, '/api/v1/analytics/reports/templates/')

