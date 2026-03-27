# -*- coding: utf-8 -*-
"""
Security Serializers - Stateless
================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class APIKeySerializer(serializers.Serializer):
    """API key serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    key_prefix = serializers.CharField(read_only=True)

    owner_id = serializers.UUIDField()
    owner_type = serializers.ChoiceField(
        choices=['user', 'organization', 'service'],
        default='user'
    )

    permissions = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    scopes = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    rate_limit = serializers.IntegerField(default=1000)
    rate_limit_period = serializers.ChoiceField(
        choices=['minute', 'hour', 'day'],
        default='hour'
    )

    is_active = serializers.BooleanField(default=True)

    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    last_used_at = serializers.DateTimeField(read_only=True, allow_null=True)

    allowed_ips = serializers.ListField(child=serializers.IPAddressField(), required=False, default=list)
    allowed_origins = serializers.ListField(child=serializers.URLField(), required=False, default=list)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class APIKeyCreateSerializer(serializers.Serializer):
    """Create API key serializer."""
    name = serializers.CharField(max_length=100)
    permissions = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    scopes = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    rate_limit = serializers.IntegerField(default=1000)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)
    allowed_ips = serializers.ListField(child=serializers.IPAddressField(), required=False, default=list)
    allowed_origins = serializers.ListField(child=serializers.URLField(), required=False, default=list)


class APIKeyResponseSerializer(serializers.Serializer):
    """API key response with full key (only shown once)."""
    id = serializers.UUIDField()
    name = serializers.CharField()
    key = serializers.CharField()  # Full key, only shown on creation
    key_prefix = serializers.CharField()
    created_at = serializers.DateTimeField()


class SecurityEventSerializer(serializers.Serializer):
    """Security event serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(required=False, allow_null=True)

    event_type = serializers.ChoiceField(
        choices=[
            'login_success', 'login_failure', 'logout',
            'password_change', 'password_reset',
            'mfa_enabled', 'mfa_disabled', 'mfa_failed',
            'api_key_created', 'api_key_revoked',
            'suspicious_activity', 'blocked_request',
            'data_export', 'account_deletion'
        ]
    )

    severity = serializers.ChoiceField(
        choices=['info', 'warning', 'critical'],
        default='info'
    )

    description = serializers.CharField()

    ip_address = serializers.IPAddressField(read_only=True)
    user_agent = serializers.CharField(read_only=True)
    location = serializers.CharField(read_only=True, allow_blank=True)

    metadata = serializers.JSONField(required=False, default=dict)

    is_flagged = serializers.BooleanField(default=False)
    is_resolved = serializers.BooleanField(default=False)
    resolved_by_id = serializers.UUIDField(read_only=True, allow_null=True)
    resolved_at = serializers.DateTimeField(read_only=True, allow_null=True)
    resolution_notes = serializers.CharField(read_only=True, allow_blank=True)

    created_at = serializers.DateTimeField(read_only=True)


class ConsentRecordSerializer(serializers.Serializer):
    """Consent record serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()

    consent_type = serializers.ChoiceField(
        choices=[
            'terms_of_service', 'privacy_policy', 'cookie_policy',
            'marketing_emails', 'data_processing', 'third_party_sharing'
        ]
    )

    version = serializers.CharField(max_length=20)

    is_granted = serializers.BooleanField()

    ip_address = serializers.IPAddressField(read_only=True)
    user_agent = serializers.CharField(read_only=True)

    granted_at = serializers.DateTimeField(read_only=True, allow_null=True)
    revoked_at = serializers.DateTimeField(read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)


class BlockedIPSerializer(serializers.Serializer):
    """Blocked IP serializer."""
    id = serializers.UUIDField(read_only=True)
    ip_address = serializers.IPAddressField()

    reason = serializers.CharField()

    block_type = serializers.ChoiceField(
        choices=['manual', 'automatic', 'firewall'],
        default='manual'
    )

    is_permanent = serializers.BooleanField(default=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)

    blocked_by_id = serializers.UUIDField(read_only=True)
    blocked_by_name = serializers.CharField(read_only=True)

    blocked_requests_count = serializers.IntegerField(read_only=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class BlockIPRequestSerializer(serializers.Serializer):
    """Block IP request serializer."""
    ip_address = serializers.IPAddressField()
    reason = serializers.CharField()
    is_permanent = serializers.BooleanField(default=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class TwoFactorSetupSerializer(serializers.Serializer):
    """2FA setup serializer."""
    secret = serializers.CharField(read_only=True)
    qr_code_url = serializers.URLField(read_only=True)
    backup_codes = serializers.ListField(child=serializers.CharField(), read_only=True)


class TwoFactorVerifySerializer(serializers.Serializer):
    """2FA verification serializer."""
    code = serializers.CharField(max_length=6, min_length=6)


class SecurityAuditSerializer(serializers.Serializer):
    """Security audit serializer."""
    user_id = serializers.UUIDField()

    # Account security
    has_strong_password = serializers.BooleanField()
    password_age_days = serializers.IntegerField()
    mfa_enabled = serializers.BooleanField()

    # Session security
    active_sessions_count = serializers.IntegerField()
    suspicious_sessions = serializers.IntegerField()

    # API security
    active_api_keys = serializers.IntegerField()
    expired_api_keys = serializers.IntegerField()

    # Recent activity
    failed_login_attempts = serializers.IntegerField()
    recent_security_events = serializers.IntegerField()

    # Risk assessment
    risk_score = serializers.IntegerField()
    risk_level = serializers.ChoiceField(choices=['low', 'medium', 'high', 'critical'])

    recommendations = serializers.ListField(child=serializers.CharField())

    audited_at = serializers.DateTimeField()

