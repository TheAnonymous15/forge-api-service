# -*- coding: utf-8 -*-
"""
ForgeForth Africa - API Service Views
=====================================
Handles API Service user management and access request operations.
All data operations are forwarded to the Data Layer.
"""
import logging
import requests
from django.conf import settings
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('api_service')

# Data Layer URL
DATA_LAYER_URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')


def forward_to_data_layer(endpoint, method='GET', data=None, params=None):
    """Forward request to Data Layer."""
    url = f"{DATA_LAYER_URL}/api/v1/api-service/{endpoint}"

    try:
        if method == 'GET':
            response = requests.get(url, params=params, timeout=30)
        elif method == 'POST':
            response = requests.post(url, json=data, timeout=30)
        elif method == 'PUT':
            response = requests.put(url, json=data, timeout=30)
        elif method == 'DELETE':
            response = requests.delete(url, timeout=30)
        else:
            return {'success': False, 'error': f'Unsupported method: {method}'}

        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Data Layer request failed: {e}")
        return {'success': False, 'error': 'Data Layer unavailable'}


# =============================================================================
# Authentication
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Authenticate an API Service user via Data Layer."""
    result = forward_to_data_layer('auth/login/', method='POST', data=request.data)

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def logout(request):
    """Logout an API Service user."""
    result = forward_to_data_layer('auth/logout/', method='POST', data=request.data)
    return Response(result)


@api_view(['POST'])
@permission_classes([AllowAny])
def change_password(request):
    """Change password for an API Service user via Data Layer."""
    result = forward_to_data_layer('auth/change-password/', method='POST', data=request.data)

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_400_BAD_REQUEST)


# =============================================================================
# Access Requests
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def create_access_request(request):
    """Create a new API Service access request."""
    result = forward_to_data_layer('access-requests/', method='POST', data=request.data)

    if result.get('success'):
        return Response(result, status=status.HTTP_201_CREATED)
    return Response(result, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_access_requests(request):
    """List all API Service access requests."""
    params = {
        'status': request.query_params.get('status'),
        'search': request.query_params.get('search'),
        'page': request.query_params.get('page', 1),
        'per_page': request.query_params.get('per_page', 20),
    }
    # Remove None values
    params = {k: v for k, v in params.items() if v is not None}

    result = forward_to_data_layer('access-requests/list/', method='GET', params=params)
    return Response(result)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_access_request(request, request_id):
    """Get a specific API Service access request."""
    result = forward_to_data_layer(f'access-requests/{request_id}/', method='GET')

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([AllowAny])
def approve_access_request(request, request_id):
    """Approve an API Service access request."""
    result = forward_to_data_layer(f'access-requests/{request_id}/approve/', method='POST', data=request.data)

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def reject_access_request(request, request_id):
    """Reject an API Service access request."""
    result = forward_to_data_layer(f'access-requests/{request_id}/reject/', method='POST', data=request.data)

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_400_BAD_REQUEST)


# =============================================================================
# User Management
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def list_users(request):
    """List all API Service users."""
    params = {
        'status': request.query_params.get('status'),
        'role': request.query_params.get('role'),
        'search': request.query_params.get('search'),
        'page': request.query_params.get('page', 1),
        'per_page': request.query_params.get('per_page', 20),
    }
    params = {k: v for k, v in params.items() if v is not None}

    result = forward_to_data_layer('users/', method='GET', params=params)
    return Response(result)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_user(request, user_id):
    """Get a specific API Service user."""
    result = forward_to_data_layer(f'users/{user_id}/', method='GET')

    if result.get('success'):
        return Response(result)
    return Response(result, status=status.HTTP_404_NOT_FOUND)


# =============================================================================
# Health Check
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """API Service health check."""
    # Check Data Layer connectivity
    data_layer_status = 'healthy'
    try:
        result = forward_to_data_layer('health/', method='GET')
        if not result.get('success'):
            data_layer_status = 'unhealthy'
    except Exception:
        data_layer_status = 'unreachable'

    return Response({
        'success': True,
        'status': 'healthy',
        'service': 'api_service',
        'data_layer': data_layer_status,
        'timestamp': timezone.now().isoformat()
    })

