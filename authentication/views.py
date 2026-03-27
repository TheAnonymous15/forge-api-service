# -*- coding: utf-8 -*-
"""
Authentication API Views - Stateless via Data Layer
====================================================
All authentication endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.authentication')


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
# Registration
# =============================================================================

@extend_schema(
    tags=['auth'],
    summary="Register new user",
    responses={
        201: OpenApiResponse(description='User created successfully'),
        400: OpenApiResponse(description='Validation error'),
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Register a new user - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)

        # Add metadata
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/register/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Partner Registration
# =============================================================================

@extend_schema(
    tags=['auth'],
    summary="Register partner/organization",
    description="Register a new partner/organization with company details",
    responses={
        201: OpenApiResponse(description='Partner registered successfully'),
        400: OpenApiResponse(description='Validation error'),
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def register_partner(request):
    """Register a new partner/organization - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)

        # Add metadata
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/register/partner/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Login
# =============================================================================

@extend_schema(
    tags=['auth'],
    summary="User login",
    responses={
        200: OpenApiResponse(description='Login successful'),
        400: OpenApiResponse(description='Invalid credentials'),
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login user - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)

        # Add metadata
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/login/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Logout
# =============================================================================

@extend_schema(tags=['auth'], summary="User logout")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """Logout user - forwards to data layer."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/logout/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Email Verification
# =============================================================================

@extend_schema(tags=['auth'], summary="Verify email")
@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def verify_email(request):
    """Verify user email address."""
    try:
        client = get_client()

        if request.method == 'GET':
            params = {
                'token': request.query_params.get('token'),
                'uid': request.query_params.get('uid'),
                'ts': request.query_params.get('ts'),
                'sig': request.query_params.get('sig'),
            }
            response, status_code = client._make_request(
                'GET', '/api/v1/auth/verify-email/',
                params=params
            )
        else:
            data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
            response, status_code = client._make_request(
                'POST', '/api/v1/auth/verify-email/',
                data=data
            )

        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Resend verification email")
@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification(request):
    """Resend email verification link."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/resend-verification/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Password Management
# =============================================================================

@extend_schema(tags=['auth'], summary="Change password")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """Change user password."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/password/change/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Request password reset")
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request(request):
    """Request password reset email."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/password/reset/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Confirm password reset")
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    """Confirm password reset with token."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/password/reset/confirm/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Verify password reset token")
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_verify_token(request):
    """Verify if a password reset token is valid before showing reset form."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/password/reset/verify-token/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Token Management
# =============================================================================

@extend_schema(tags=['auth'], summary="Refresh access token")
@api_view(['POST'])
@permission_classes([AllowAny])
def token_refresh(request):
    """Refresh access token using refresh token."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/token/refresh/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Verify token validity")
@api_view(['POST'])
@permission_classes([AllowAny])
def token_verify(request):
    """Verify if a token is valid."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/token/verify/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Blacklist token")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def token_blacklist(request):
    """Blacklist/revoke a token."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/token/blacklist/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Two-Factor Authentication
# =============================================================================

@extend_schema(tags=['auth', '2fa'], summary="Enable 2FA")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enable_2fa(request):
    """Enable two-factor authentication."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/enable/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth', '2fa'], summary="Disable 2FA")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def disable_2fa(request):
    """Disable two-factor authentication."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/disable/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth', '2fa'], summary="Verify 2FA code")
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_2fa(request):
    """Verify 2FA code during login."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/verify/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth', '2fa'], summary="Get 2FA backup codes")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_backup_codes(request):
    """Get 2FA backup codes."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        response, status_code = client._make_request(
            'GET', '/api/v1/auth/2fa/backup-codes/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth', '2fa'], summary="Regenerate backup codes")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def regenerate_backup_codes(request):
    """Regenerate 2FA backup codes."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/backup-codes/regenerate/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Session Management
# =============================================================================

@extend_schema(tags=['auth'], summary="Get active sessions")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_sessions(request):
    """Get user's active sessions."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        response, status_code = client._make_request(
            'GET', '/api/v1/auth/sessions/',
            params={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Revoke session")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def revoke_session(request, session_id):
    """Revoke a specific session."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        response, status_code = client._make_request(
            'POST', f'/api/v1/auth/sessions/{session_id}/revoke/',
            data={'user_id': user_id}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


@extend_schema(tags=['auth'], summary="Revoke all sessions")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def revoke_all_sessions(request):
    """Revoke all sessions except current."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')
        data['user_id'] = user_id

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/sessions/revoke-all/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)


# =============================================================================
# Login History
# =============================================================================

@extend_schema(tags=['auth'], summary="Get login history")
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def login_history(request):
    """Get user's login history."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        response, status_code = client._make_request(
            'GET', '/api/v1/auth/login-history/',
            params={'user_id': user_id, **request.query_params.dict()}
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)

