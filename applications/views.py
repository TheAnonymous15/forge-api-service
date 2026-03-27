# -*- coding: utf-8 -*-
"""
Applications API Views - Stateless via Data Layer
==================================================
All endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.applications')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


# =============================================================================
# Applications
# =============================================================================

@extend_schema(tags=['applications'], summary="List applications")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def application_list(request):
    """List user's applications."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        params = request.query_params.dict()
        params['user_id'] = user_id
        response, status_code = client._make_request(
            'GET', '/api/v1/applications/',
            params=params
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Get application detail")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def application_detail(request, application_id):
    """Get application details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/applications/{application_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Create application")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def application_create(request):
    """Create a new application."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['applicant_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/applications/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Update application")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def application_update(request, application_id):
    """Update an application."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/applications/{application_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Delete application")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def application_delete(request, application_id):
    """Delete an application."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/applications/{application_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Get my applications")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_applications(request):
    """Get current user's applications."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        params = request.query_params.dict()
        params['user_id'] = user_id
        response, status_code = client._make_request(
            'GET', '/api/v1/applications/my/',
            params=params
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Submit application")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def application_submit(request, application_id):
    """Submit a draft application."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/{application_id}/submit/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Withdraw application")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def application_withdraw(request, application_id):
    """Withdraw an application."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/{application_id}/withdraw/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Star/unstar application")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def application_toggle_star(request, application_id):
    """Toggle starred status on application."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/{application_id}/toggle-star/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Archive/unarchive application")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def application_toggle_archive(request, application_id):
    """Toggle archived status on application."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/{application_id}/toggle-archive/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Get application status history")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def application_status_history(request, application_id):
    """Get status history for an application."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/applications/{application_id}/history/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Interviews
# =============================================================================

@extend_schema(tags=['applications'], summary="List interviews")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def interview_list(request):
    """List user's interviews."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        params = request.query_params.dict()
        params['user_id'] = user_id
        response, status_code = client._make_request(
            'GET', '/api/v1/applications/interviews/',
            params=params
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Get interview detail")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def interview_detail(request, interview_id):
    """Get interview details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/applications/interviews/{interview_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Schedule interview")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def interview_schedule(request):
    """Schedule a new interview."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/applications/interviews/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Update interview")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def interview_update(request, interview_id):
    """Update an interview."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/applications/interviews/{interview_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Cancel interview")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def interview_cancel(request, interview_id):
    """Cancel an interview."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/interviews/{interview_id}/cancel/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Confirm interview attendance")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def interview_confirm(request, interview_id):
    """Confirm interview attendance."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/interviews/{interview_id}/confirm/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Saved Opportunities
# =============================================================================

@extend_schema(tags=['applications'], summary="List saved opportunities")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def saved_list(request):
    """List user's saved opportunities."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/applications/saved/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Save opportunity")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def save_opportunity(request, opportunity_id):
    """Save an opportunity."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/applications/saved/{opportunity_id}/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['applications'], summary="Unsave opportunity")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def unsave_opportunity(request, opportunity_id):
    """Remove saved opportunity."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/applications/saved/{opportunity_id}/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)

