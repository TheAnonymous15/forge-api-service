# -*- coding: utf-8 -*-
"""
Media API Views - Stateless via Data Layer
==========================================
All endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
import base64
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from drf_spectacular.utils import extend_schema

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.media')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


# =============================================================================
# Media Files
# =============================================================================

@extend_schema(tags=['media'], summary="List media files")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def media_list(request):
    """List user's media files."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Upload media file")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def media_upload(request):
    """Upload a media file."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        # Handle file upload
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)

        # Encode file content for transmission
        file_content = base64.b64encode(file.read()).decode('utf-8')

        data = {
            'user_id': user_id,
            'filename': file.name,
            'content_type': file.content_type,
            'file_content': file_content,
            'file_size': file.size,
            **{k: v for k, v in request.data.items() if k != 'file'}
        }

        response, status_code = client._make_request(
            'POST', '/api/v1/media/upload/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Get media file detail")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def media_detail(request, media_id):
    """Get media file details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/media/{media_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Delete media file")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def media_delete(request, media_id):
    """Delete a media file."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/media/{media_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Process media file")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def media_process(request, media_id):
    """Start processing job for media file."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/media/{media_id}/process/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Documents
# =============================================================================

@extend_schema(tags=['media'], summary="List documents")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_list(request):
    """List user's documents."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/documents/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Upload document")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def document_upload(request):
    """Upload a document."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)

        file_content = base64.b64encode(file.read()).decode('utf-8')

        data = {
            'user_id': user_id,
            'filename': file.name,
            'content_type': file.content_type,
            'file_content': file_content,
            'file_size': file.size,
            **{k: v for k, v in request.data.items() if k != 'file'}
        }

        response, status_code = client._make_request(
            'POST', '/api/v1/media/documents/upload/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Get document detail")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_detail(request, document_id):
    """Get document details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/media/documents/{document_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Delete document")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def document_delete(request, document_id):
    """Delete a document."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/media/documents/{document_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Set primary document")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def document_set_primary(request, document_id):
    """Set document as primary."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/media/documents/{document_id}/set-primary/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Document statistics")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_stats(request):
    """Get document statistics for the user."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/documents/stats/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Rename document")
@api_view(['POST', 'PATCH'])
@permission_classes([IsAuthenticated])
def document_rename(request, document_id):
    """Rename a document."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'PATCH', f'/api/v1/media/documents/{document_id}/rename/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Preview document")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_preview(request, document_id):
    """Get document preview URL or content."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/media/documents/{document_id}/preview/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Download document")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def document_download(request, document_id):
    """Get document download URL or content."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/media/documents/{document_id}/download/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Update document")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def document_update(request, document_id):
    """Update document metadata."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/media/documents/{document_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Resume Builder
# =============================================================================

@extend_schema(tags=['resume'], summary="Get resume data")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resume_get(request):
    """Get user's resume data."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/resume/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['resume'], summary="Save resume")
@api_view(['POST', 'PUT'])
@permission_classes([IsAuthenticated])
def resume_save(request):
    """Save user's resume data."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/media/resume/save/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['resume'], summary="Analyze resume")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resume_analyze(request):
    """Analyze resume for ATS compatibility and improvements."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/media/resume/analyze/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['resume'], summary="Get resume suggestions")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resume_suggestions(request):
    """Get AI-powered suggestions for resume improvement."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/resume/suggestions/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['resume'], summary="Export resume as PDF")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resume_export_pdf(request):
    """Export resume as PDF."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/media/resume/export/pdf/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['resume'], summary="Export resume as HTML")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resume_export_html(request):
    """Export resume as HTML."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/media/resume/export/html/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Processing Jobs
# =============================================================================

@extend_schema(tags=['media'], summary="List processing jobs")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def job_list(request):
    """List user's processing jobs."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/media/jobs/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['media'], summary="Get job status")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def job_status(request, job_id):
    """Get processing job status."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/media/jobs/{job_id}/status/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)

