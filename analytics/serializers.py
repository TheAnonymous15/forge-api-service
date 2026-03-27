# -*- coding: utf-8 -*-
"""
Analytics Serializers - Stateless
=================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class PageViewSerializer(serializers.Serializer):
    """Page view serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(required=False, allow_null=True)
    session_id = serializers.CharField(max_length=100)
    page_url = serializers.URLField()
    page_title = serializers.CharField(max_length=200, required=False)
    referrer = serializers.URLField(required=False, allow_blank=True)
    ip_address = serializers.IPAddressField(read_only=True)
    user_agent = serializers.CharField(read_only=True)
    device_type = serializers.CharField(read_only=True)
    browser = serializers.CharField(read_only=True)
    os = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    city = serializers.CharField(read_only=True)
    duration_seconds = serializers.IntegerField(required=False, allow_null=True)
    created_at = serializers.DateTimeField(read_only=True)


class UserEventSerializer(serializers.Serializer):
    """User event serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(required=False, allow_null=True)
    session_id = serializers.CharField(max_length=100)
    event_type = serializers.CharField(max_length=100)
    event_category = serializers.CharField(max_length=100, required=False)
    event_action = serializers.CharField(max_length=100)
    event_label = serializers.CharField(max_length=200, required=False)
    event_value = serializers.IntegerField(required=False, allow_null=True)
    page_url = serializers.URLField(required=False)
    element_id = serializers.CharField(max_length=100, required=False)
    element_class = serializers.CharField(max_length=200, required=False)
    metadata = serializers.JSONField(required=False, default=dict)
    created_at = serializers.DateTimeField(read_only=True)


class PlatformMetricSnapshotSerializer(serializers.Serializer):
    """Platform metric snapshot serializer."""
    id = serializers.UUIDField(read_only=True)
    metric_date = serializers.DateField()

    # User metrics
    total_users = serializers.IntegerField(default=0)
    active_users = serializers.IntegerField(default=0)
    new_users = serializers.IntegerField(default=0)
    verified_users = serializers.IntegerField(default=0)

    # Organization metrics
    total_organizations = serializers.IntegerField(default=0)
    verified_organizations = serializers.IntegerField(default=0)
    new_organizations = serializers.IntegerField(default=0)

    # Opportunity metrics
    total_opportunities = serializers.IntegerField(default=0)
    active_opportunities = serializers.IntegerField(default=0)
    new_opportunities = serializers.IntegerField(default=0)

    # Application metrics
    total_applications = serializers.IntegerField(default=0)
    new_applications = serializers.IntegerField(default=0)

    # Engagement metrics
    page_views = serializers.IntegerField(default=0)
    unique_visitors = serializers.IntegerField(default=0)
    avg_session_duration = serializers.FloatField(default=0.0)

    created_at = serializers.DateTimeField(read_only=True)


class ReportSerializer(serializers.Serializer):
    """Report serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=200)
    report_type = serializers.ChoiceField(
        choices=['users', 'organizations', 'opportunities', 'applications', 'engagement', 'custom']
    )
    description = serializers.CharField(required=False, allow_blank=True)
    parameters = serializers.JSONField(default=dict)
    schedule = serializers.ChoiceField(
        choices=['once', 'daily', 'weekly', 'monthly'],
        default='once'
    )
    recipients = serializers.ListField(child=serializers.EmailField(), required=False, default=list)
    format = serializers.ChoiceField(
        choices=['pdf', 'csv', 'excel', 'json'],
        default='pdf'
    )
    status = serializers.ChoiceField(
        choices=['pending', 'generating', 'completed', 'failed'],
        read_only=True
    )
    file_url = serializers.URLField(read_only=True, allow_null=True)
    created_by_id = serializers.UUIDField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    generated_at = serializers.DateTimeField(read_only=True, allow_null=True)


class ReportCreateSerializer(serializers.Serializer):
    """Create report serializer."""
    name = serializers.CharField(max_length=200)
    report_type = serializers.ChoiceField(
        choices=['users', 'organizations', 'opportunities', 'applications', 'engagement', 'custom']
    )
    description = serializers.CharField(required=False, allow_blank=True)
    parameters = serializers.JSONField(default=dict)
    format = serializers.ChoiceField(
        choices=['pdf', 'csv', 'excel', 'json'],
        default='pdf'
    )
    recipients = serializers.ListField(child=serializers.EmailField(), required=False, default=list)


class DashboardStatsSerializer(serializers.Serializer):
    """Dashboard statistics serializer."""
    total_users = serializers.IntegerField()
    active_users_today = serializers.IntegerField()
    new_users_week = serializers.IntegerField()
    total_organizations = serializers.IntegerField()
    active_opportunities = serializers.IntegerField()
    applications_today = serializers.IntegerField()
    page_views_today = serializers.IntegerField()
    conversion_rate = serializers.FloatField()

