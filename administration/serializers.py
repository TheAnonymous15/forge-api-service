# -*- coding: utf-8 -*-
"""
Administration Serializers - Stateless
======================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class StaffRoleSerializer(serializers.Serializer):
    """Staff role serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(read_only=True)
    description = serializers.CharField(required=False, allow_blank=True)
    permissions = serializers.JSONField(default=dict)
    is_system_role = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(default=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class StaffRoleAssignmentSerializer(serializers.Serializer):
    """Staff role assignment serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField()
    user_email = serializers.EmailField(read_only=True)
    user_name = serializers.CharField(read_only=True)
    role_id = serializers.UUIDField()
    role_name = serializers.CharField(read_only=True)
    assigned_by_id = serializers.UUIDField(read_only=True)
    assigned_by_name = serializers.CharField(read_only=True)
    is_active = serializers.BooleanField(default=True)
    assigned_at = serializers.DateTimeField(read_only=True)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class FeatureFlagSerializer(serializers.Serializer):
    """Feature flag serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=100)
    slug = serializers.CharField(read_only=True)
    description = serializers.CharField(required=False, allow_blank=True)
    is_enabled = serializers.BooleanField(default=False)
    rollout_percentage = serializers.IntegerField(default=0, min_value=0, max_value=100)
    target_users = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)
    target_organizations = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)
    metadata = serializers.JSONField(required=False, default=dict)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class AdminAuditLogSerializer(serializers.Serializer):
    """Admin audit log serializer."""
    id = serializers.UUIDField(read_only=True)
    user_id = serializers.UUIDField(read_only=True)
    user_email = serializers.EmailField(read_only=True)
    action = serializers.CharField(read_only=True)
    resource_type = serializers.CharField(read_only=True)
    resource_id = serializers.UUIDField(read_only=True, allow_null=True)
    changes = serializers.JSONField(read_only=True)
    ip_address = serializers.IPAddressField(read_only=True)
    user_agent = serializers.CharField(read_only=True)
    status = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)


class SupportTicketSerializer(serializers.Serializer):
    """Support ticket serializer."""
    id = serializers.UUIDField(read_only=True)
    ticket_number = serializers.CharField(read_only=True)
    user_id = serializers.UUIDField()
    user_email = serializers.EmailField(read_only=True)
    user_name = serializers.CharField(read_only=True)
    subject = serializers.CharField(max_length=200)
    description = serializers.CharField()
    category = serializers.ChoiceField(
        choices=['account', 'technical', 'billing', 'feedback', 'other'],
        default='other'
    )
    priority = serializers.ChoiceField(
        choices=['low', 'medium', 'high', 'urgent'],
        default='medium'
    )
    status = serializers.ChoiceField(
        choices=['open', 'in_progress', 'waiting', 'resolved', 'closed'],
        default='open'
    )
    assigned_to_id = serializers.UUIDField(required=False, allow_null=True)
    assigned_to_name = serializers.CharField(read_only=True)
    resolution = serializers.CharField(required=False, allow_blank=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
    resolved_at = serializers.DateTimeField(read_only=True, allow_null=True)


class SupportTicketCreateSerializer(serializers.Serializer):
    """Create support ticket serializer."""
    subject = serializers.CharField(max_length=200)
    description = serializers.CharField()
    category = serializers.ChoiceField(
        choices=['account', 'technical', 'billing', 'feedback', 'other'],
        default='other'
    )
    priority = serializers.ChoiceField(
        choices=['low', 'medium', 'high', 'urgent'],
        default='medium'
    )

