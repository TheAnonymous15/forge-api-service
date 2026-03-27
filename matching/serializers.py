# -*- coding: utf-8 -*-
"""
Matching Serializers - Stateless
================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class MatchScoreSerializer(serializers.Serializer):
    """Match score serializer."""
    id = serializers.UUIDField(read_only=True)
    talent_id = serializers.UUIDField()
    opportunity_id = serializers.UUIDField()
    overall_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    skill_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    experience_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    education_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    location_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    salary_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    score_breakdown = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class RecommendationSerializer(serializers.Serializer):
    """Recommendation serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()
    target_id = serializers.UUIDField()
    rec_type = serializers.ChoiceField(choices=['opportunity', 'talent', 'organization'])
    relevance_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    reason = serializers.CharField(read_only=True)
    rank = serializers.IntegerField(read_only=True)
    is_viewed = serializers.BooleanField(read_only=True)
    is_clicked = serializers.BooleanField(read_only=True)
    is_saved = serializers.BooleanField(read_only=True)
    is_dismissed = serializers.BooleanField(read_only=True)
    metadata = serializers.JSONField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    expires_at = serializers.DateTimeField(read_only=True)


class SearchIndexSerializer(serializers.Serializer):
    """Search index serializer."""
    id = serializers.UUIDField(read_only=True)
    content_type = serializers.CharField()
    object_id = serializers.UUIDField()
    content = serializers.CharField(read_only=True)
    boost_factor = serializers.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    metadata = serializers.JSONField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

