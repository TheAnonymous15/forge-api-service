# -*- coding: utf-8 -*-
"""
Intelligence Serializers - Stateless
====================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class SkillTaxonomySerializer(serializers.Serializer):
    """Skill taxonomy serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(read_only=True)
    category = serializers.CharField(max_length=100)
    subcategory = serializers.CharField(max_length=100, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)

    related_skills = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    aliases = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    demand_score = serializers.FloatField(read_only=True, allow_null=True)
    growth_rate = serializers.FloatField(read_only=True, allow_null=True)

    is_verified = serializers.BooleanField(default=False)
    is_active = serializers.BooleanField(default=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class CVParseResultSerializer(serializers.Serializer):
    """CV parse result serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()
    document_id = serializers.UUIDField()

    raw_text = serializers.CharField(read_only=True)

    # Extracted data
    name = serializers.CharField(read_only=True, allow_blank=True)
    email = serializers.EmailField(read_only=True, allow_blank=True)
    phone = serializers.CharField(read_only=True, allow_blank=True)
    location = serializers.CharField(read_only=True, allow_blank=True)

    summary = serializers.CharField(read_only=True, allow_blank=True)

    skills = serializers.ListField(child=serializers.DictField(), read_only=True)
    experience = serializers.ListField(child=serializers.DictField(), read_only=True)
    education = serializers.ListField(child=serializers.DictField(), read_only=True)
    certifications = serializers.ListField(child=serializers.DictField(), read_only=True)
    languages = serializers.ListField(child=serializers.DictField(), read_only=True)

    confidence_score = serializers.FloatField(read_only=True)

    status = serializers.ChoiceField(
        choices=['pending', 'processing', 'completed', 'failed'],
        read_only=True
    )
    error_message = serializers.CharField(read_only=True, allow_blank=True)

    created_at = serializers.DateTimeField(read_only=True)
    processed_at = serializers.DateTimeField(read_only=True, allow_null=True)


class TalentScoreSerializer(serializers.Serializer):
    """Talent score serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()

    overall_score = serializers.FloatField()

    # Component scores
    profile_completeness = serializers.FloatField()
    skills_score = serializers.FloatField()
    experience_score = serializers.FloatField()
    education_score = serializers.FloatField()
    activity_score = serializers.FloatField()
    engagement_score = serializers.FloatField()

    # Breakdown
    score_breakdown = serializers.JSONField(read_only=True)

    percentile = serializers.IntegerField(read_only=True)
    rank_category = serializers.CharField(read_only=True)

    recommendations = serializers.ListField(child=serializers.CharField(), read_only=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class SkillExtractionSerializer(serializers.Serializer):
    """Skill extraction serializer."""
    id = serializers.UUIDField(read_only=True)
    source_text = serializers.CharField()
    source_type = serializers.ChoiceField(
        choices=['cv', 'job_description', 'profile', 'document']
    )

    extracted_skills = serializers.ListField(child=serializers.DictField(), read_only=True)

    confidence_scores = serializers.JSONField(read_only=True)

    status = serializers.ChoiceField(
        choices=['pending', 'processing', 'completed', 'failed'],
        read_only=True
    )

    created_at = serializers.DateTimeField(read_only=True)
    processed_at = serializers.DateTimeField(read_only=True, allow_null=True)


class IntelligenceInsightSerializer(serializers.Serializer):
    """Intelligence insight serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(required=False, allow_null=True)
    organization_id = serializers.UUIDField(required=False, allow_null=True)

    insight_type = serializers.ChoiceField(
        choices=['profile', 'market', 'skill_gap', 'career', 'hiring', 'trend']
    )

    title = serializers.CharField(max_length=200)
    description = serializers.CharField()

    data = serializers.JSONField()

    priority = serializers.ChoiceField(
        choices=['low', 'medium', 'high'],
        default='medium'
    )

    action_items = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    is_dismissed = serializers.BooleanField(default=False)
    is_actioned = serializers.BooleanField(default=False)

    valid_until = serializers.DateTimeField(required=False, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)


class SkillAnalysisRequestSerializer(serializers.Serializer):
    """Skill analysis request serializer."""
    text = serializers.CharField()
    source_type = serializers.ChoiceField(
        choices=['cv', 'job_description', 'profile', 'document'],
        default='document'
    )
    extract_experience_levels = serializers.BooleanField(default=True)
    match_taxonomy = serializers.BooleanField(default=True)


class MarketInsightSerializer(serializers.Serializer):
    """Market insight serializer."""
    skill_name = serializers.CharField()
    demand_score = serializers.FloatField()
    growth_rate = serializers.FloatField()
    average_salary = serializers.DecimalField(max_digits=12, decimal_places=2, allow_null=True)
    job_count = serializers.IntegerField()
    top_industries = serializers.ListField(child=serializers.CharField())
    related_skills = serializers.ListField(child=serializers.CharField())
    trend = serializers.ChoiceField(choices=['rising', 'stable', 'declining'])

