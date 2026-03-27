# -*- coding: utf-8 -*-
"""
Media Serializers - Stateless
=============================
No model dependencies - API Service is stateless.
"""
from rest_framework import serializers


class MediaFileSerializer(serializers.Serializer):
    """Media file serializer."""
    id = serializers.UUIDField(read_only=True)
    owner_id = serializers.UUIDField()

    filename = serializers.CharField(max_length=255)
    original_filename = serializers.CharField(max_length=255, read_only=True)

    file_type = serializers.ChoiceField(
        choices=['image', 'document', 'video', 'audio', 'other']
    )
    mime_type = serializers.CharField(max_length=100, read_only=True)
    file_extension = serializers.CharField(max_length=20, read_only=True)

    file_size = serializers.IntegerField(read_only=True)
    file_url = serializers.URLField(read_only=True)

    # Image-specific
    width = serializers.IntegerField(read_only=True, allow_null=True)
    height = serializers.IntegerField(read_only=True, allow_null=True)
    thumbnail_url = serializers.URLField(read_only=True, allow_null=True)

    # Processing
    is_processed = serializers.BooleanField(read_only=True)
    processing_status = serializers.ChoiceField(
        choices=['pending', 'processing', 'completed', 'failed'],
        read_only=True
    )

    # Metadata
    metadata = serializers.JSONField(required=False, default=dict)

    # Visibility
    is_public = serializers.BooleanField(default=False)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class MediaFileUploadSerializer(serializers.Serializer):
    """Media file upload serializer."""
    file = serializers.FileField()
    file_type = serializers.ChoiceField(
        choices=['image', 'document', 'video', 'audio', 'other'],
        required=False
    )
    is_public = serializers.BooleanField(default=False)
    metadata = serializers.JSONField(required=False, default=dict)


class DocumentSerializer(serializers.Serializer):
    """Document serializer."""
    id = serializers.UUIDField(read_only=True)
    owner_id = serializers.UUIDField()
    media_file_id = serializers.UUIDField()

    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)

    doc_type = serializers.ChoiceField(
        choices=['resume', 'cover_letter', 'certificate', 'portfolio', 'id_document', 'contract', 'other'],
        default='other'
    )

    # PDF-specific
    pages = serializers.IntegerField(read_only=True, allow_null=True)
    extracted_text = serializers.CharField(read_only=True, allow_blank=True)

    is_primary = serializers.BooleanField(default=False)

    file_url = serializers.URLField(read_only=True)
    preview_url = serializers.URLField(read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)


class DocumentUploadSerializer(serializers.Serializer):
    """Document upload serializer."""
    file = serializers.FileField()
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    doc_type = serializers.ChoiceField(
        choices=['resume', 'cover_letter', 'certificate', 'portfolio', 'id_document', 'contract', 'other'],
        default='other'
    )
    is_primary = serializers.BooleanField(default=False)


class ProcessingJobSerializer(serializers.Serializer):
    """Processing job serializer."""
    id = serializers.UUIDField(read_only=True)
    media_file_id = serializers.UUIDField()

    job_type = serializers.ChoiceField(
        choices=['image_resize', 'image_compress', 'pdf_convert', 'video_transcode', 'thumbnail', 'extract_text']
    )

    status = serializers.ChoiceField(
        choices=['pending', 'processing', 'completed', 'failed'],
        read_only=True
    )

    progress = serializers.IntegerField(read_only=True)

    input_params = serializers.JSONField(required=False, default=dict)
    output_data = serializers.JSONField(read_only=True)

    error_message = serializers.CharField(read_only=True, allow_blank=True)

    started_at = serializers.DateTimeField(read_only=True, allow_null=True)
    completed_at = serializers.DateTimeField(read_only=True, allow_null=True)

    created_at = serializers.DateTimeField(read_only=True)


class ImageProcessRequestSerializer(serializers.Serializer):
    """Image processing request serializer."""
    file = serializers.FileField()
    operations = serializers.ListField(
        child=serializers.ChoiceField(choices=['resize', 'compress', 'thumbnail', 'watermark']),
        required=False,
        default=['compress']
    )
    max_width = serializers.IntegerField(required=False, default=1920)
    max_height = serializers.IntegerField(required=False, default=1080)
    quality = serializers.IntegerField(required=False, default=85, min_value=1, max_value=100)
    format = serializers.ChoiceField(
        choices=['webp', 'jpeg', 'png'],
        required=False,
        default='webp'
    )


class DocumentProcessRequestSerializer(serializers.Serializer):
    """Document processing request serializer."""
    file = serializers.FileField()
    operations = serializers.ListField(
        child=serializers.ChoiceField(choices=['convert_pdf', 'extract_text', 'compress', 'thumbnail']),
        required=False,
        default=['convert_pdf']
    )
    extract_text = serializers.BooleanField(default=True)

