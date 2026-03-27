# -*- coding: utf-8 -*-
"""
Organizations API Views - Stateless via Data Layer
===================================================
All endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.organizations')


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
# Partner Authentication (Separate from Talent Auth)
# =============================================================================

@extend_schema(tags=['partner-auth'], summary="Register partner/organization")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_register(request):
    """Register a new partner/organization - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        
        # Add metadata
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]
        
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/register/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Partner login")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_login(request):
    """Authenticate partner user - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        
        # Add metadata
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]
        
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/login/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Partner logout")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_logout(request):
    """Logout partner user - forwards to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/logout/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Verify partner email")
@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def partner_verify_email(request):
    """Verify partner email address - forwards to data layer."""
    try:
        client = get_client()
        
        if request.method == 'GET':
            response, status_code = client._make_request(
                'GET', '/api/v1/organizations/partners/auth/verify-email/',
                params=request.query_params.dict()
            )
        else:
            response, status_code = client._make_request(
                'POST', '/api/v1/organizations/partners/auth/verify-email/',
                data=request.data
            )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Resend partner verification email")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_resend_verification(request):
    """Resend verification email to partner - forwards to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/resend-verification/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Request partner password reset")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_password_reset_request(request):
    """Request password reset for partner - forwards to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/password/reset/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Confirm partner password reset")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_password_reset_confirm(request):
    """Confirm password reset for partner - forwards to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/password/reset/confirm/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


@extend_schema(tags=['partner-auth'], summary="Verify partner password reset token")
@api_view(['POST'])
@permission_classes([AllowAny])
def partner_password_reset_verify_token(request):
    """Verify password reset token for partner - forwards to data layer."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/partners/auth/password/reset/verify-token/',
            data=request.data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'success': False, 'error': e.message}, status=e.status_code)


# =============================================================================
# Industries
# =============================================================================

@extend_schema(tags=['organizations'], summary="List industries")
@api_view(['GET'])
@permission_classes([AllowAny])
def industry_list(request):
    """List all active industries."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/organizations/industries/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get industry detail")
@api_view(['GET'])
@permission_classes([AllowAny])
def industry_detail(request, industry_id):
    """Get industry details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/industries/{industry_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Organizations
# =============================================================================

@extend_schema(tags=['organizations'], summary="List organizations")
@api_view(['GET'])
@permission_classes([AllowAny])
def organization_list(request):
    """List verified organizations."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/organizations/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization detail")
@api_view(['GET'])
@permission_classes([AllowAny])
def organization_detail(request, org_id):
    """Get organization details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Create organization")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_create(request):
    """Create a new organization."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['owner_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Update organization")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def organization_update(request, org_id):
    """Update an organization."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/organizations/{org_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Delete organization")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def organization_delete(request, org_id):
    """Delete an organization."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/organizations/{org_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get my organizations")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_organizations(request):
    """Get organizations where user is a member."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'GET', '/api/v1/organizations/my/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization members")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def organization_members(request, org_id):
    """Get organization members."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/members/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Add organization member")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_add_member(request, org_id):
    """Add a member to organization."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/{org_id}/members/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Update organization member")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def organization_update_member(request, org_id, member_id):
    """Update a member's role."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/organizations/{org_id}/members/{member_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Remove organization member")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def organization_remove_member(request, org_id, member_id):
    """Remove a member from organization."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/organizations/{org_id}/members/{member_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization locations")
@api_view(['GET'])
@permission_classes([AllowAny])
def organization_locations(request, org_id):
    """Get organization locations."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/locations/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Add organization location")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_add_location(request, org_id):
    """Add a location to organization."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/{org_id}/locations/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


# =============================================================================
# Opportunities
# =============================================================================

@extend_schema(tags=['organizations'], summary="List opportunities")
@api_view(['GET'])
@permission_classes([AllowAny])
def opportunity_list(request):
    """List published opportunities."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', '/api/v1/organizations/opportunities/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get opportunity detail")
@api_view(['GET'])
@permission_classes([AllowAny])
def opportunity_detail(request, opportunity_id):
    """Get opportunity details."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/opportunities/{opportunity_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get opportunity by slug")
@api_view(['GET'])
@permission_classes([AllowAny])
def opportunity_by_slug(request, slug):
    """Get opportunity by slug."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/opportunities/slug/{slug}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Create opportunity")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def opportunity_create(request):
    """Create a new opportunity."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['posted_by_id'] = user_id
        response, status_code = client._make_request(
            'POST', '/api/v1/organizations/opportunities/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Update opportunity")
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def opportunity_update(request, opportunity_id):
    """Update an opportunity."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            request.method, f'/api/v1/organizations/opportunities/{opportunity_id}/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Delete opportunity")
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def opportunity_delete(request, opportunity_id):
    """Delete an opportunity."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'DELETE', f'/api/v1/organizations/opportunities/{opportunity_id}/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Publish opportunity")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def opportunity_publish(request, opportunity_id):
    """Publish an opportunity."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/opportunities/{opportunity_id}/publish/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Close opportunity")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def opportunity_close(request, opportunity_id):
    """Close an opportunity."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/opportunities/{opportunity_id}/close/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get opportunity applications")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def opportunity_applications(request, opportunity_id):
    """Get applications for an opportunity."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/opportunities/{opportunity_id}/applications/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization opportunities")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def organization_opportunities(request, org_id):
    """Get all opportunities for an organization."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/opportunities/',
            params=request.query_params.dict()
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization dashboard")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def organization_dashboard(request, org_id):
    """Get organization dashboard data."""
    try:
        client = get_client()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/dashboard/'
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Get organization analytics")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def organization_analytics(request, org_id):
    """Get organization analytics."""
    try:
        client = get_client()
        params = request.query_params.dict()
        response, status_code = client._make_request(
            'GET', f'/api/v1/organizations/{org_id}/analytics/',
            params=params
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Verify organization")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_verify(request, org_id):
    """Request organization verification."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/{org_id}/verify/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Follow organization")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_follow(request, org_id):
    """Follow an organization."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/{org_id}/follow/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)


@extend_schema(tags=['organizations'], summary="Unfollow organization")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def organization_unfollow(request, org_id):
    """Unfollow an organization."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        response, status_code = client._make_request(
            'POST', f'/api/v1/organizations/{org_id}/unfollow/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({'error': e.message}, status=e.status_code)

