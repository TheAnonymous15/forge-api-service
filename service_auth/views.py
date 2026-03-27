# -*- coding: utf-8 -*-
"""
ForgeForth Africa API Service - Service Auth Views
==================================================
Service authentication and access request forwarding views.
All requests are forwarded to the Data Layer.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.service_auth')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


# =============================================================================
# API Service Authentication
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_login(request):
    """Forward API Service login to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['ip_address'] = get_client_ip(request)
        
        response, status_code = client._make_request(
            'POST', '/api/v1/service-auth/api-service/login/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_verify(request):
    """Forward API Service token verification to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/service-auth/api-service/verify/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def api_service_users(request):
    """Forward API Service users list/create to data layer."""
    try:
        client = get_client()
        if request.method == 'GET':
            response, status_code = client._make_request(
                'GET', '/api/v1/service-auth/api-service/users/',
                params=request.query_params.dict()
            )
        else:
            response, status_code = client._make_request(
                'POST', '/api/v1/service-auth/api-service/users/',
                data=request.data
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def api_service_user_manage(request, user_id):
    """Forward API Service user management to data layer."""
    try:
        client = get_client()
        method = request.method.upper()
        
        if method == 'GET':
            response, status_code = client._make_request(
                'GET', f'/api/v1/service-auth/api-service/users/{user_id}/'
            )
        elif method in ['PUT', 'PATCH']:
            response, status_code = client._make_request(
                method, f'/api/v1/service-auth/api-service/users/{user_id}/',
                data=request.data
            )
        else:  # DELETE
            response, status_code = client._make_request(
                'DELETE', f'/api/v1/service-auth/api-service/users/{user_id}/'
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


# =============================================================================
# Data Layer Authentication
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_login(request):
    """Forward Data Layer login to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['ip_address'] = get_client_ip(request)
        
        response, status_code = client._make_request(
            'POST', '/api/v1/service-auth/data-layer/login/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_verify(request):
    """Forward Data Layer token verification to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/service-auth/data-layer/verify/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def data_layer_users(request):
    """Forward Data Layer users list/create to data layer."""
    try:
        client = get_client()
        if request.method == 'GET':
            response, status_code = client._make_request(
                'GET', '/api/v1/service-auth/data-layer/users/',
                params=request.query_params.dict()
            )
        else:
            response, status_code = client._make_request(
                'POST', '/api/v1/service-auth/data-layer/users/',
                data=request.data
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def data_layer_user_manage(request, user_id):
    """Forward Data Layer user management to data layer."""
    try:
        client = get_client()
        method = request.method.upper()
        
        if method == 'GET':
            response, status_code = client._make_request(
                'GET', f'/api/v1/service-auth/data-layer/users/{user_id}/'
            )
        elif method in ['PUT', 'PATCH']:
            response, status_code = client._make_request(
                method, f'/api/v1/service-auth/data-layer/users/{user_id}/',
                data=request.data
            )
        else:  # DELETE
            response, status_code = client._make_request(
                'DELETE', f'/api/v1/service-auth/data-layer/users/{user_id}/'
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


# =============================================================================
# Access Requests
# =============================================================================

@api_view(['POST'])
@permission_classes([AllowAny])
def create_access_request(request):
    """Forward access request creation to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]
        
        response, status_code = client._make_request(
            'POST', '/api/v1/service-auth/access-request/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        logger.error(f"Access request creation failed: {e.message}")
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET'])
@permission_classes([AllowAny])
def list_access_requests(request):
    """Forward access requests list to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/service-auth/access-requests/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_access_request(request, request_id):
    """Forward access request detail to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/service-auth/access-requests/{request_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['POST'])
@permission_classes([AllowAny])
def approve_access_request(request, request_id):
    """Forward access request approval to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/service-auth/access-requests/{request_id}/approve/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@api_view(['POST'])
@permission_classes([AllowAny])
def reject_access_request(request, request_id):
    """Forward access request rejection to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/service-auth/access-requests/{request_id}/reject/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)

