# -*- coding: utf-8 -*-
"""
API Service - Matching Views (Stateless Forwarder)
==================================================
Forwards all matching requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.forwarder import forward_request


class MatchScoreViewSet(viewsets.ViewSet):
    """
    Match Score ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List match scores."""
        return forward_request(request, '/api/v1/matching/scores/')

    def retrieve(self, request, pk=None):
        """Get match score detail."""
        return forward_request(request, f'/api/v1/matching/scores/{pk}/')

    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """Calculate match score between talent and opportunity."""
        return forward_request(request, '/api/v1/matching/scores/calculate/')

    @action(detail=False, methods=['get'])
    def my_scores(self, request):
        """Get current user's match scores."""
        return forward_request(request, '/api/v1/matching/scores/my-scores/')

    @action(detail=False, methods=['get'])
    def top_matches(self, request):
        """Get top matches for user."""
        return forward_request(request, '/api/v1/matching/scores/top-matches/')

    @action(detail=True, methods=['get'])
    def breakdown(self, request, pk=None):
        """Get score breakdown."""
        return forward_request(request, f'/api/v1/matching/scores/{pk}/breakdown/')


class RecommendationViewSet(viewsets.ViewSet):
    """
    Recommendation ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List recommendations."""
        return forward_request(request, '/api/v1/matching/recommendations/')

    def retrieve(self, request, pk=None):
        """Get recommendation detail."""
        return forward_request(request, f'/api/v1/matching/recommendations/{pk}/')

    def destroy(self, request, pk=None):
        """Dismiss recommendation."""
        return forward_request(request, f'/api/v1/matching/recommendations/{pk}/')

    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """Dismiss recommendation."""
        return forward_request(request, f'/api/v1/matching/recommendations/{pk}/dismiss/')

    @action(detail=True, methods=['post'])
    def save(self, request, pk=None):
        """Save recommendation."""
        return forward_request(request, f'/api/v1/matching/recommendations/{pk}/save/')

    @action(detail=True, methods=['post'])
    def viewed(self, request, pk=None):
        """Mark recommendation as viewed."""
        return forward_request(request, f'/api/v1/matching/recommendations/{pk}/viewed/')

    @action(detail=False, methods=['get'])
    def opportunities(self, request):
        """Get opportunity recommendations for talent."""
        return forward_request(request, '/api/v1/matching/recommendations/opportunities/')

    @action(detail=False, methods=['get'])
    def talents(self, request):
        """Get talent recommendations for organization."""
        return forward_request(request, '/api/v1/matching/recommendations/talents/')

    @action(detail=False, methods=['post'])
    def refresh(self, request):
        """Refresh recommendations."""
        return forward_request(request, '/api/v1/matching/recommendations/refresh/')

