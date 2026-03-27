# -*- coding: utf-8 -*-
"""
Users API Views - Stateless via Data Layer
==========================================
All endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from drf_spectacular.utils import extend_schema

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.users')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


# =============================================================================
# User Management
# =============================================================================

@extend_schema(tags=['users'], summary="List users (admin only)")
@api_view(['GET'])
@permission_classes([IsAdminUser])
def user_list(request):
    """List all users (admin only)."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/users/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Get user by ID")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_detail(request, user_id):
    """Get user details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/users/{user_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Get current user")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_me(request):
    """Get current user's details."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', f'/api/v1/users/{user_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Update user")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def user_update(request, user_id):
    """Update user details."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/users/{user_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Deactivate user")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def user_deactivate(request, user_id=None):
    """Deactivate a user account."""
    try:
        client = get_client()
        current_user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        target_user_id = user_id or current_user_id
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['requester_id'] = current_user_id
        response, status_code = client._make_request(
            'POST', f'/api/v1/users/{target_user_id}/deactivate/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Reactivate user (admin)")
@api_view(['POST'])
@permission_classes([IsAdminUser])
def user_reactivate(request, user_id):
    """Reactivate a user account (admin only)."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/users/{user_id}/reactivate/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Delete user (admin)")
@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def user_delete(request, user_id):
    """Delete a user (admin only)."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/users/{user_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Get user statistics")
@api_view(['GET'])
@permission_classes([IsAdminUser])
def user_stats(request):
    """Get user statistics (admin only)."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/users/stats/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Search users")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_search(request):
    """Search users by name or email."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/users/search/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Verify user email (admin)")
@api_view(['POST'])
@permission_classes([IsAdminUser])
def user_verify_email(request, user_id):
    """Manually verify user email (admin only)."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/users/{user_id}/verify-email/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['users'], summary="Change user role (admin)")
@api_view(['POST'])
@permission_classes([IsAdminUser])
def user_change_role(request, user_id):
    """Change user role (admin only)."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/users/{user_id}/change-role/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)

