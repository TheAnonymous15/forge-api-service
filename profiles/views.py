# -*- coding: utf-8 -*-
"""
Profiles API Views - Stateless via Data Layer
==============================================
All endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, OpenApiParameter

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.profiles')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


# =============================================================================
# Talent Profiles
# =============================================================================

@extend_schema(tags=['profiles'], summary="List talent profiles")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_list(request):
    """List all public talent profiles."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Get talent profile by ID")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_detail(request, profile_id):
    """Get a specific talent profile."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/profiles/{profile_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Get or update current user's profile")
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_me(request):
    """Get or update the current user's profile."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        if request.method == 'GET':
            response, status_code = client._make_request(
                'GET', f'/api/v1/profiles/me/',
                params={'user_id': user_id}
            )
        else:
            data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
            data['user_id'] = user_id
            response, status_code = client._make_request(
                request.method, '/api/v1/profiles/me/',
                data=data
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Create talent profile")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def profile_create(request):
    """Create a new talent profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Update talent profile")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_update(request, profile_id):
    """Update a talent profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/{profile_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Delete talent profile")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def profile_delete(request, profile_id):
    """Delete a talent profile."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/{profile_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Increment profile views")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def profile_increment_views(request, profile_id):
    """Increment profile view count."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/{profile_id}/increment_views/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Skills
# =============================================================================

@extend_schema(tags=['profiles'], summary="List all skills")
@api_view(['GET'])
@permission_classes([AllowAny])
def skill_list(request):
    """List all available skills."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/skills/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Get skill categories")
@api_view(['GET'])
@permission_classes([AllowAny])
def skill_categories(request):
    """Get list of skill categories."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/skills/categories/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Search skills")
@api_view(['GET'])
@permission_classes([AllowAny])
def skill_search(request):
    """Search skills by name."""
    try:
        client = get_client()
        query = request.query_params.get('q', '')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/skills/search/',
            params={'q': query}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Talent Skills
# =============================================================================

@extend_schema(tags=['profiles'], summary="List user's skills")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def talent_skill_list(request):
    """List current user's skills."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/talent-skills/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add skill to profile")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def talent_skill_add(request):
    """Add a skill to user's profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/talent-skills/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add multiple skills")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def talent_skill_bulk_add(request):
    """Add multiple skills at once."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/talent-skills/bulk_add/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Remove skill from profile")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def talent_skill_remove(request, skill_id):
    """Remove a skill from user's profile."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/talent-skills/{skill_id}/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Education
# =============================================================================

@extend_schema(tags=['profiles'], summary="List user's education")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def education_list(request):
    """List current user's education entries."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/education/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add education entry")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def education_add(request):
    """Add education entry to profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/education/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Update education entry")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def education_update(request, education_id):
    """Update an education entry."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/education/{education_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Delete education entry")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def education_delete(request, education_id):
    """Delete an education entry."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/education/{education_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Work Experience
# =============================================================================

@extend_schema(tags=['profiles'], summary="List user's work experience")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def experience_list(request):
    """List current user's work experience."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/experience/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add work experience")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def experience_add(request):
    """Add work experience to profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/experience/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Update work experience")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def experience_update(request, experience_id):
    """Update a work experience entry."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/experience/{experience_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Delete work experience")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def experience_delete(request, experience_id):
    """Delete a work experience entry."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/experience/{experience_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Certifications
# =============================================================================

@extend_schema(tags=['profiles'], summary="List user's certifications")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def certification_list(request):
    """List current user's certifications."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/certifications/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add certification")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def certification_add(request):
    """Add certification to profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/certifications/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Update certification")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def certification_update(request, certification_id):
    """Update a certification."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/certifications/{certification_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Delete certification")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def certification_delete(request, certification_id):
    """Delete a certification."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/certifications/{certification_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Languages
# =============================================================================

@extend_schema(tags=['profiles'], summary="List user's languages")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def language_list(request):
    """List current user's languages."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/languages/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Add language")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def language_add(request):
    """Add language to profile."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/languages/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Update language")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def language_update(request, language_id):
    """Update a language entry."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/languages/{language_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['profiles'], summary="Delete language")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def language_delete(request, language_id):
    """Delete a language entry."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/languages/{language_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Connections & Networking
# =============================================================================

@extend_schema(tags=['networking'], summary="List connections")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def connection_list(request):
    """List user's connections."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/connections/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="List connection requests")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def connection_requests(request):
    """List pending connection requests."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/connections/requests/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="Get connection suggestions")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def connection_suggestions(request):
    """Get suggested connections based on profile."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/connections/suggestions/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="Send connection request")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def connection_send_request(request, user_id):
    """Send a connection request to another user."""
    try:
        client = get_client()
        from_user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['from_user_id'] = from_user_id
        data['to_user_id'] = str(user_id)
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/connections/{user_id}/connect/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="Accept connection request")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def connection_accept(request, connection_id):
    """Accept a connection request."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/connections/{connection_id}/accept/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="Decline connection request")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def connection_decline(request, connection_id):
    """Decline a connection request."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/connections/{connection_id}/decline/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['networking'], summary="Remove connection")
@api_view(['POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def connection_remove(request, connection_id):
    """Remove an existing connection."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/connections/{connection_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Mentorship
# =============================================================================

@extend_schema(tags=['mentorship'], summary="List mentors")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mentor_list(request):
    """List available mentors."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/mentors/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Search mentors")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mentor_search(request):
    """Search for mentors by skills, industry, etc."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/mentors/search/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Become a mentor")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def become_mentor(request):
    """Apply to become a mentor."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/mentors/become/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="List my mentors")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_mentors(request):
    """List user's current mentors."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/mentors/my-mentors/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="List my mentees")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_mentees(request):
    """List user's current mentees (if mentor)."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/mentors/my-mentees/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Get mentor details")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mentor_detail(request, mentor_id):
    """Get mentor profile details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/profiles/mentors/{mentor_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Request mentorship")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mentor_request(request, mentor_id):
    """Request mentorship from a mentor."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['mentee_id'] = user_id
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/mentors/{mentor_id}/request/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Accept mentorship request")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mentor_accept(request, request_id):
    """Accept a mentorship request."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/mentors/requests/{request_id}/accept/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['mentorship'], summary="Decline mentorship request")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mentor_decline(request, request_id):
    """Decline a mentorship request."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/mentors/requests/{request_id}/decline/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Progress & Goals
# =============================================================================

@extend_schema(tags=['progress'], summary="Get progress overview")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def progress_overview(request):
    """Get user's overall progress overview."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/progress/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['progress'], summary="Get progress stats")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def progress_stats(request):
    """Get detailed progress statistics."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/progress/stats/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="List goals")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def goal_list(request):
    """List user's goals."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/goals/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="Create goal")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def goal_create(request):
    """Create a new goal."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/goals/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="Get goal details")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def goal_detail(request, goal_id):
    """Get goal details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/profiles/goals/{goal_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="Update goal")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def goal_update(request, goal_id):
    """Update a goal."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/profiles/goals/{goal_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="Delete goal")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def goal_delete(request, goal_id):
    """Delete a goal."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/profiles/goals/{goal_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['goals'], summary="Mark goal complete")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def goal_complete(request, goal_id):
    """Mark a goal as complete."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/goals/{goal_id}/complete/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['activities'], summary="List activities")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def activity_list(request):
    """List user's activities."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/activities/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['activities'], summary="Log activity")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def activity_log(request):
    """Log a new activity."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/profiles/activities/log/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['contributions'], summary="List contributions")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def contribution_list(request):
    """List user's contributions."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/contributions/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Learning & Development
# =============================================================================

@extend_schema(tags=['learning'], summary="Learning overview")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_overview(request):
    """Get user's learning overview and progress."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/learning/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['learning'], summary="List courses")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_courses(request):
    """List available learning courses."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/learning/courses/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['learning'], summary="Get course details")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_course_detail(request, course_id):
    """Get course details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/profiles/learning/courses/{course_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['learning'], summary="Enroll in course")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def learning_course_enroll(request, course_id):
    """Enroll in a learning course."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id
        response, status_code = client._make_request(
            'POST', f'/api/v1/profiles/learning/courses/{course_id}/enroll/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['learning'], summary="Get course progress")
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def learning_course_progress(request, course_id):
    """Get or update course progress."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        if request.method == 'GET':
            response, status_code = client._make_request(
                'GET', f'/api/v1/profiles/learning/courses/{course_id}/progress/',
                params={'user_id': user_id}
            )
        else:
            data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
            data['user_id'] = user_id
            response, status_code = client._make_request(
                'POST', f'/api/v1/profiles/learning/courses/{course_id}/progress/',
                data=data
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['learning'], summary="Get learning recommendations")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def learning_recommendations(request):
    """Get personalized learning recommendations."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/profiles/learning/recommendations/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)

