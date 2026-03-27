# -*- coding: utf-8 -*-
"""
API Service - Intelligence Views (Stateless Forwarder)
======================================================
Forwards all intelligence requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.forwarder import forward_request
from .serializers import (
    SkillTaxonomySerializer,
    CVParseResultSerializer,
    TalentScoreSerializer,
    SkillExtractionSerializer,
    IntelligenceInsightSerializer,
    SkillAnalysisRequestSerializer,
)


class SkillTaxonomyViewSet(viewsets.ViewSet):
    """
    Skill Taxonomy ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List skills in taxonomy."""
        return forward_request(request, '/api/v1/intelligence/skills-taxonomy/')

    def create(self, request):
        """Create skill in taxonomy."""
        return forward_request(request, '/api/v1/intelligence/skills-taxonomy/')

    def retrieve(self, request, pk=None):
        """Get skill detail."""
        return forward_request(request, f'/api/v1/intelligence/skills-taxonomy/{pk}/')

    def update(self, request, pk=None):
        """Update skill."""
        return forward_request(request, f'/api/v1/intelligence/skills-taxonomy/{pk}/')

    def partial_update(self, request, pk=None):
        """Partial update skill."""
        return forward_request(request, f'/api/v1/intelligence/skills-taxonomy/{pk}/')

    def destroy(self, request, pk=None):
        """Delete skill."""
        return forward_request(request, f'/api/v1/intelligence/skills-taxonomy/{pk}/')

    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get skill categories."""
        return forward_request(request, '/api/v1/intelligence/skills-taxonomy/categories/')

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search skills."""
        return forward_request(request, '/api/v1/intelligence/skills-taxonomy/search/')

    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending skills."""
        return forward_request(request, '/api/v1/intelligence/skills-taxonomy/trending/')

    @action(detail=True, methods=['get'])
    def related(self, request, pk=None):
        """Get related skills."""
        return forward_request(request, f'/api/v1/intelligence/skills-taxonomy/{pk}/related/')


class CVParseResultViewSet(viewsets.ViewSet):
    """
    CV Parse Result ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List CV parse results."""
        return forward_request(request, '/api/v1/intelligence/cv-parse/')

    def create(self, request):
        """Submit CV for parsing."""
        return forward_request(request, '/api/v1/intelligence/cv-parse/')

    def retrieve(self, request, pk=None):
        """Get parse result detail."""
        return forward_request(request, f'/api/v1/intelligence/cv-parse/{pk}/')

    def destroy(self, request, pk=None):
        """Delete parse result."""
        return forward_request(request, f'/api/v1/intelligence/cv-parse/{pk}/')

    @action(detail=True, methods=['post'])
    def reparse(self, request, pk=None):
        """Re-parse a CV."""
        return forward_request(request, f'/api/v1/intelligence/cv-parse/{pk}/reparse/')

    @action(detail=True, methods=['get'])
    def extracted_skills(self, request, pk=None):
        """Get extracted skills from CV."""
        return forward_request(request, f'/api/v1/intelligence/cv-parse/{pk}/extracted-skills/')


class TalentScoreViewSet(viewsets.ViewSet):
    """
    Talent Score ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List talent scores."""
        return forward_request(request, '/api/v1/intelligence/talent-scores/')

    def retrieve(self, request, pk=None):
        """Get talent score detail."""
        return forward_request(request, f'/api/v1/intelligence/talent-scores/{pk}/')

    @action(detail=False, methods=['get'])
    def my_score(self, request):
        """Get current user's talent score."""
        return forward_request(request, '/api/v1/intelligence/talent-scores/my-score/')

    @action(detail=False, methods=['post'])
    def calculate(self, request):
        """Calculate/recalculate talent score."""
        return forward_request(request, '/api/v1/intelligence/talent-scores/calculate/')

    @action(detail=True, methods=['get'])
    def breakdown(self, request, pk=None):
        """Get score breakdown."""
        return forward_request(request, f'/api/v1/intelligence/talent-scores/{pk}/breakdown/')

    @action(detail=True, methods=['get'])
    def recommendations(self, request, pk=None):
        """Get score improvement recommendations."""
        return forward_request(request, f'/api/v1/intelligence/talent-scores/{pk}/recommendations/')


class IntelligenceInsightViewSet(viewsets.ViewSet):
    """
    Intelligence Insight ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List insights."""
        return forward_request(request, '/api/v1/intelligence/insights/')

    def retrieve(self, request, pk=None):
        """Get insight detail."""
        return forward_request(request, f'/api/v1/intelligence/insights/{pk}/')

    def destroy(self, request, pk=None):
        """Delete/dismiss insight."""
        return forward_request(request, f'/api/v1/intelligence/insights/{pk}/')

    @action(detail=True, methods=['post'])
    def dismiss(self, request, pk=None):
        """Dismiss insight."""
        return forward_request(request, f'/api/v1/intelligence/insights/{pk}/dismiss/')

    @action(detail=True, methods=['post'])
    def mark_actioned(self, request, pk=None):
        """Mark insight as actioned."""
        return forward_request(request, f'/api/v1/intelligence/insights/{pk}/action/')

    @action(detail=False, methods=['get'])
    def profile_insights(self, request):
        """Get profile improvement insights."""
        return forward_request(request, '/api/v1/intelligence/insights/profile/')

    @action(detail=False, methods=['get'])
    def market_insights(self, request):
        """Get market insights."""
        return forward_request(request, '/api/v1/intelligence/insights/market/')

    @action(detail=False, methods=['get'])
    def career_insights(self, request):
        """Get career insights."""
        return forward_request(request, '/api/v1/intelligence/insights/career/')


class SkillExtractionViewSet(viewsets.ViewSet):
    """
    Skill Extraction ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['post'])
    def extract(self, request):
        """Extract skills from text."""
        serializer = SkillAnalysisRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        return forward_request(request, '/api/v1/intelligence/skill-extraction/extract/')

    @action(detail=False, methods=['post'])
    def analyze(self, request):
        """Analyze skills from text."""
        return forward_request(request, '/api/v1/intelligence/skill-extraction/analyze/')

    @action(detail=False, methods=['post'])
    def match(self, request):
        """Match extracted skills to taxonomy."""
        return forward_request(request, '/api/v1/intelligence/skill-extraction/match/')

