# -*- coding: utf-8 -*-
"""
Communications Serializers - Stateless
======================================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class NotificationSerializer(serializers.Serializer):
    """Notification serializer."""
    id = serializers.UUIDField(read_only=True)
    recipient_id = serializers.UUIDField()
    recipient_email = serializers.EmailField(read_only=True)

    notif_type = serializers.ChoiceField(
        choices=['info', 'success', 'warning', 'error', 'application', 'interview', 'message', 'system']
    )
    channel = serializers.ChoiceField(
        choices=['in_app', 'email', 'sms', 'push'],
        default='in_app'
    )

    title = serializers.CharField(max_length=200)
    body = serializers.CharField()
    action_url = serializers.URLField(required=False, allow_blank=True)

    ref_type = serializers.CharField(max_length=50, required=False, allow_blank=True)
    ref_id = serializers.UUIDField(required=False, allow_null=True)

    data = serializers.JSONField(required=False, default=dict)

    is_read = serializers.BooleanField(default=False)
    read_at = serializers.DateTimeField(read_only=True, allow_null=True)

    status = serializers.ChoiceField(
        choices=['pending', 'sent', 'delivered', 'failed'],
        default='pending'
    )
    sent_at = serializers.DateTimeField(read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)


class NotificationCreateSerializer(serializers.Serializer):
    """Create notification serializer."""
    recipient_id = serializers.UUIDField()
    notif_type = serializers.ChoiceField(
        choices=['info', 'success', 'warning', 'error', 'application', 'interview', 'message', 'system']
    )
    channel = serializers.ChoiceField(
        choices=['in_app', 'email', 'sms', 'push'],
        default='in_app'
    )
    title = serializers.CharField(max_length=200)
    body = serializers.CharField()
    action_url = serializers.URLField(required=False, allow_blank=True)
    data = serializers.JSONField(required=False, default=dict)


class EmailLogSerializer(serializers.Serializer):
    """Email log serializer."""
    id = serializers.UUIDField(read_only=True)
    recipient_id = serializers.UUIDField(required=False, allow_null=True)
    recipient_email = serializers.EmailField()

    email_type = serializers.CharField(max_length=50)
    subject = serializers.CharField(max_length=200)
    body_html = serializers.CharField(required=False)
    body_text = serializers.CharField(required=False)

    from_email = serializers.EmailField()
    reply_to = serializers.EmailField(required=False, allow_blank=True)

    status = serializers.ChoiceField(
        choices=['pending', 'sent', 'delivered', 'bounced', 'failed'],
        default='pending'
    )

    provider = serializers.CharField(max_length=50, read_only=True)
    provider_message_id = serializers.CharField(read_only=True, allow_blank=True)

    error_message = serializers.CharField(read_only=True, allow_blank=True)

    sent_at = serializers.DateTimeField(read_only=True, allow_null=True)
    opened_at = serializers.DateTimeField(read_only=True, allow_null=True)
    clicked_at = serializers.DateTimeField(read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)


class MessageSerializer(serializers.Serializer):
    """Message serializer."""
    id = serializers.UUIDField(read_only=True)
    sender_id = serializers.UUIDField()
    sender_name = serializers.CharField(read_only=True)
    recipient_id = serializers.UUIDField()
    recipient_name = serializers.CharField(read_only=True)

    subject = serializers.CharField(max_length=200, required=False, allow_blank=True)
    body = serializers.CharField()

    thread_id = serializers.UUIDField(required=False, allow_null=True)
    parent_id = serializers.UUIDField(required=False, allow_null=True)

    is_read = serializers.BooleanField(default=False)
    read_at = serializers.DateTimeField(read_only=True, allow_null=True)

    attachments = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)

    created_at = serializers.DateTimeField(read_only=True)


class MessageCreateSerializer(serializers.Serializer):
    """Create message serializer."""
    recipient_id = serializers.UUIDField()
    subject = serializers.CharField(max_length=200, required=False, allow_blank=True)
    body = serializers.CharField()
    thread_id = serializers.UUIDField(required=False, allow_null=True)
    parent_id = serializers.UUIDField(required=False, allow_null=True)
    attachments = serializers.ListField(child=serializers.UUIDField(), required=False, default=list)


class AnnouncementSerializer(serializers.Serializer):
    """Announcement serializer."""
    id = serializers.UUIDField(read_only=True)
    title = serializers.CharField(max_length=200)
    body = serializers.CharField()

    announcement_type = serializers.ChoiceField(
        choices=['info', 'maintenance', 'feature', 'promotion', 'urgent'],
        default='info'
    )

    target_audience = serializers.ChoiceField(
        choices=['all', 'talents', 'organizations', 'admins'],
        default='all'
    )

    is_active = serializers.BooleanField(default=True)
    is_pinned = serializers.BooleanField(default=False)

    start_date = serializers.DateTimeField(required=False, allow_null=True)
    end_date = serializers.DateTimeField(required=False, allow_null=True)

    action_url = serializers.URLField(required=False, allow_blank=True)
    action_text = serializers.CharField(max_length=50, required=False, allow_blank=True)

    created_by_id = serializers.UUIDField(read_only=True)
    created_by_name = serializers.CharField(read_only=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class BlastEmailSerializer(serializers.Serializer):
    """Blast email serializer."""
    id = serializers.UUIDField(read_only=True)
    name = serializers.CharField(max_length=200)
    subject = serializers.CharField(max_length=200)
    body_html = serializers.CharField()
    body_text = serializers.CharField(required=False)

    target_audience = serializers.ChoiceField(
        choices=['all', 'talents', 'organizations', 'custom'],
        default='all'
    )
    custom_recipients = serializers.ListField(child=serializers.EmailField(), required=False, default=list)

    status = serializers.ChoiceField(
        choices=['draft', 'scheduled', 'sending', 'sent', 'cancelled'],
        default='draft'
    )

    scheduled_at = serializers.DateTimeField(required=False, allow_null=True)
    sent_at = serializers.DateTimeField(read_only=True, allow_null=True)

    total_recipients = serializers.IntegerField(read_only=True)
    sent_count = serializers.IntegerField(read_only=True)
    delivered_count = serializers.IntegerField(read_only=True)
    opened_count = serializers.IntegerField(read_only=True)
    clicked_count = serializers.IntegerField(read_only=True)
    bounced_count = serializers.IntegerField(read_only=True)

    created_by_id = serializers.UUIDField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)

