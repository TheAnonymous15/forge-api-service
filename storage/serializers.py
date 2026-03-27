# -*- coding: utf-8 -*-
"""
Storage Serializers - Stateless
===============================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class StoredFileSerializer(serializers.Serializer):
    """Stored file serializer."""
    id = serializers.UUIDField(read_only=True)
    owner_id = serializers.UUIDField()

    filename = serializers.CharField(max_length=255)
    original_filename = serializers.CharField(max_length=255, read_only=True)

    category = serializers.ChoiceField(
        choices=['document', 'image', 'video', 'audio', 'archive', 'other'],
        default='other'
    )

    mime_type = serializers.CharField(max_length=100, read_only=True)
    file_extension = serializers.CharField(max_length=20, read_only=True)
    file_size = serializers.IntegerField(read_only=True)

    storage_path = serializers.CharField(read_only=True)
    storage_backend = serializers.ChoiceField(
        choices=['local', 's3', 'gcs', 'azure'],
        read_only=True
    )

    checksum = serializers.CharField(read_only=True)

    access_level = serializers.ChoiceField(
        choices=['private', 'internal', 'public'],
        default='private'
    )

    download_url = serializers.URLField(read_only=True)
    preview_url = serializers.URLField(read_only=True, allow_null=True)

    download_count = serializers.IntegerField(read_only=True)
    last_accessed_at = serializers.DateTimeField(read_only=True, allow_null=True)

    metadata = serializers.JSONField(required=False, default=dict)
    tags = serializers.ListField(child=serializers.CharField(), required=False, default=list)

    expires_at = serializers.DateTimeField(required=False, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class FileUploadSerializer(serializers.Serializer):
    """File upload serializer."""
    file = serializers.FileField()
    category = serializers.ChoiceField(
        choices=['document', 'image', 'video', 'audio', 'archive', 'other'],
        required=False
    )
    access_level = serializers.ChoiceField(
        choices=['private', 'internal', 'public'],
        default='private'
    )
    metadata = serializers.JSONField(required=False, default=dict)
    tags = serializers.ListField(child=serializers.CharField(), required=False, default=list)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class FileUpdateSerializer(serializers.Serializer):
    """File update serializer."""
    filename = serializers.CharField(max_length=255, required=False)
    access_level = serializers.ChoiceField(
        choices=['private', 'internal', 'public'],
        required=False
    )
    metadata = serializers.JSONField(required=False)
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    expires_at = serializers.DateTimeField(required=False, allow_null=True)


class BulkUploadSerializer(serializers.Serializer):
    """Bulk upload serializer."""
    files = serializers.ListField(child=serializers.FileField())
    category = serializers.ChoiceField(
        choices=['document', 'image', 'video', 'audio', 'archive', 'other'],
        required=False
    )
    access_level = serializers.ChoiceField(
        choices=['private', 'internal', 'public'],
        default='private'
    )


class StorageQuotaSerializer(serializers.Serializer):
    """Storage quota serializer."""
    user_id = serializers.UUIDField(read_only=True)

    total_quota_bytes = serializers.IntegerField()
    used_bytes = serializers.IntegerField(read_only=True)
    available_bytes = serializers.IntegerField(read_only=True)

    usage_percentage = serializers.FloatField(read_only=True)

    file_count = serializers.IntegerField(read_only=True)

    # Usage breakdown by category
    documents_bytes = serializers.IntegerField(read_only=True)
    images_bytes = serializers.IntegerField(read_only=True)
    videos_bytes = serializers.IntegerField(read_only=True)
    audio_bytes = serializers.IntegerField(read_only=True)
    other_bytes = serializers.IntegerField(read_only=True)

    last_calculated_at = serializers.DateTimeField(read_only=True)


class SignedURLRequestSerializer(serializers.Serializer):
    """Signed URL request serializer."""
    file_id = serializers.UUIDField()
    expiry_minutes = serializers.IntegerField(default=60, min_value=1, max_value=1440)
    operation = serializers.ChoiceField(
        choices=['download', 'upload', 'delete'],
        default='download'
    )


class SignedURLResponseSerializer(serializers.Serializer):
    """Signed URL response serializer."""
    file_id = serializers.UUIDField()
    signed_url = serializers.URLField()
    expires_at = serializers.DateTimeField()
    operation = serializers.CharField()


class FileSearchSerializer(serializers.Serializer):
    """File search serializer."""
    query = serializers.CharField(required=False, allow_blank=True)
    category = serializers.ChoiceField(
        choices=['document', 'image', 'video', 'audio', 'archive', 'other', ''],
        required=False,
        allow_blank=True
    )
    tags = serializers.ListField(child=serializers.CharField(), required=False)
    access_level = serializers.ChoiceField(
        choices=['private', 'internal', 'public', ''],
        required=False,
        allow_blank=True
    )
    min_size = serializers.IntegerField(required=False, allow_null=True)
    max_size = serializers.IntegerField(required=False, allow_null=True)
    created_after = serializers.DateTimeField(required=False, allow_null=True)
    created_before = serializers.DateTimeField(required=False, allow_null=True)
    sort_by = serializers.ChoiceField(
        choices=['created_at', 'filename', 'file_size', 'download_count'],
        default='created_at'
    )
    sort_order = serializers.ChoiceField(
        choices=['asc', 'desc'],
        default='desc'
    )

