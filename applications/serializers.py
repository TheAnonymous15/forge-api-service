# -*- coding: utf-8 -*-
"""
Applications Serializers - Stateless
====================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class ApplicationSerializer(serializers.Serializer):
    """Application serializer."""
    id = serializers.UUIDField(read_only=True)
    applicant_id = serializers.UUIDField()
    applicant_name = serializers.CharField(read_only=True)
    applicant_email = serializers.EmailField(read_only=True)
    opportunity_id = serializers.UUIDField()
    opportunity_title = serializers.CharField(read_only=True)
    organization_id = serializers.UUIDField(read_only=True)
    organization_name = serializers.CharField(read_only=True)

    status = serializers.ChoiceField(
        choices=['submitted', 'screening', 'shortlisted', 'interviewing', 'offered', 'hired', 'rejected', 'withdrawn'],
        default='submitted'
    )

    cover_letter = serializers.CharField(required=False, allow_blank=True)
    resume_id = serializers.UUIDField(required=False, allow_null=True)
    portfolio_url = serializers.URLField(required=False, allow_blank=True)
    linkedin_url = serializers.URLField(required=False, allow_blank=True)

    answers = serializers.JSONField(required=False, default=dict)
    notes = serializers.CharField(required=False, allow_blank=True)
    rating = serializers.IntegerField(required=False, allow_null=True, min_value=1, max_value=5)

    match_score = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    submitted_at = serializers.DateTimeField(read_only=True)


class ApplicationCreateSerializer(serializers.Serializer):
    """Create application serializer."""
    opportunity_id = serializers.UUIDField()
    cover_letter = serializers.CharField(required=False, allow_blank=True)
    resume_id = serializers.UUIDField(required=False, allow_null=True)
    portfolio_url = serializers.URLField(required=False, allow_blank=True)
    linkedin_url = serializers.URLField(required=False, allow_blank=True)
    answers = serializers.JSONField(required=False, default=dict)


class ApplicationStatusUpdateSerializer(serializers.Serializer):
    """Update application status serializer."""
    status = serializers.ChoiceField(
        choices=['submitted', 'screening', 'shortlisted', 'interviewing', 'offered', 'hired', 'rejected', 'withdrawn']
    )
    notes = serializers.CharField(required=False, allow_blank=True)


class ApplicationStatusHistorySerializer(serializers.Serializer):
    """Application status history serializer."""
    id = serializers.UUIDField(read_only=True)
    application_id = serializers.UUIDField(read_only=True)
    from_status = serializers.CharField(read_only=True, allow_null=True)
    to_status = serializers.CharField(read_only=True)
    changed_by_id = serializers.UUIDField(read_only=True)
    changed_by_name = serializers.CharField(read_only=True)
    notes = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)


class InterviewSerializer(serializers.Serializer):
    """Interview serializer."""
    id = serializers.UUIDField(read_only=True)
    application_id = serializers.UUIDField()
    interview_type = serializers.ChoiceField(
        choices=['phone', 'video', 'onsite', 'technical', 'panel'],
        default='video'
    )
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    scheduled_at = serializers.DateTimeField()
    duration_minutes = serializers.IntegerField(default=60)
    location = serializers.CharField(max_length=200, required=False, allow_blank=True)
    meeting_link = serializers.URLField(required=False, allow_blank=True)

    interviewers = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)
    interviewer_names = serializers.ListField(child=serializers.CharField(), read_only=True)

    status = serializers.ChoiceField(
        choices=['scheduled', 'confirmed', 'completed', 'cancelled', 'rescheduled', 'no_show'],
        default='scheduled'
    )

    feedback = serializers.CharField(required=False, allow_blank=True)
    rating = serializers.IntegerField(required=False, allow_null=True, min_value=1, max_value=5)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class InterviewCreateSerializer(serializers.Serializer):
    """Create interview serializer."""
    application_id = serializers.UUIDField()
    interview_type = serializers.ChoiceField(
        choices=['phone', 'video', 'onsite', 'technical', 'panel'],
        default='video'
    )
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    scheduled_at = serializers.DateTimeField()
    duration_minutes = serializers.IntegerField(default=60)
    location = serializers.CharField(max_length=200, required=False, allow_blank=True)
    meeting_link = serializers.URLField(required=False, allow_blank=True)
    interviewers = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)


class SavedOpportunitySerializer(serializers.Serializer):
    """Saved opportunity serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(read_only=True)
    opportunity_id = serializers.UUIDField()
    opportunity_title = serializers.CharField(read_only=True)
    opportunity_organization = serializers.CharField(read_only=True)
    notes = serializers.CharField(required=False, allow_blank=True)
    saved_at = serializers.DateTimeField(read_only=True)

