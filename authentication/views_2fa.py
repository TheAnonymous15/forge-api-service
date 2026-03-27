# -*- coding: utf-8 -*-
"""
Two-Factor Authentication Views - Stateless via Data Layer
==========================================================
All 2FA endpoints forward requests to the Data Layer service.
API Service does NOT have direct database access.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, OpenApiResponse

from core.data_layer_client import get_data_layer_client, DataLayerException
from .services import TwoFactorUtils

logger = logging.getLogger('api_service.authentication.2fa')


def get_client():
    """Get data layer client instance."""
    return get_data_layer_client()


def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


@extend_schema(tags=['auth', '2fa'], summary="Setup 2FA")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def setup_2fa(request):
    """Initialize 2FA setup - generate secret and QR code."""
    try:
        client = get_client()
        user_id = str(request.user.id) if hasattr(request.user, 'id') else request.headers.get('X-User-ID')

        # Generate secret locally (stateless operation)
        secret = TwoFactorUtils.generate_secret()
        email = request.user.email if hasattr(request.user, 'email') else request.data.get('email', '')
        qr_code = TwoFactorUtils.generate_qr_code(email, secret)

        # Send to data layer to store the pending secret
        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/setup/',
            data={
                'user_id': user_id,
                'secret': secret,
            }
        )

        if response.get('success'):
            # Add generated data to response
            response['data'] = {
                'secret': secret,
                'qr_code': qr_code,
                'backup_codes': response.get('data', {}).get('backup_codes', [])
            }

        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)
    except ImportError as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_501_NOT_IMPLEMENTED)


@extend_schema(tags=['auth', '2fa'], summary="Enable 2FA")
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enable_2fa(request):
    """Enable 2FA after verifying code."""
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


@extend_schema(tags=['auth', '2fa'], summary="Get backup codes")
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


@extend_schema(tags=['auth', '2fa'], summary="Verify backup code")
@api_view(['POST'])
@permission_classes([AllowAny])
def verify_backup_code(request):
    """Verify a backup code during login."""
    try:
        client = get_client()
        data = request.data.copy() if hasattr(request.data, 'copy') else dict(request.data)
        data['ip_address'] = get_client_ip(request)
        data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        response, status_code = client._make_request(
            'POST', '/api/v1/auth/2fa/verify-backup/',
            data=data
        )
        return Response(response, status=status_code)
    except DataLayerException as e:
        return Response({
            'success': False,
            'error': e.message
        }, status=e.status_code)

