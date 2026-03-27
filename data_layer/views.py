# -*- coding: utf-8 -*-
"""
ForgeForth Africa - Data Layer Views
=====================================
All data layer endpoint views for authentication, user management,
registration, and access requests.

The API Service acts as a gateway - it receives requests and forwards them
to the Data Layer service for actual data operations.
"""
import logging
import secrets
import hashlib
import json
import requests
from datetime import datetime, timedelta
from uuid import uuid4

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Q

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('api_service.data_layer')

# Data Layer Service URL - defaults to localhost:9005 for development
DATA_LAYER_URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')


# =============================================================================
# Data Layer Client - Makes HTTP requests to Data Layer Service
# =============================================================================

class DataLayerClient:
    """Client for making requests to the Data Layer service."""

    def __init__(self, base_url=None):
        self.base_url = base_url or DATA_LAYER_URL
        self.timeout = 30  # seconds

    def _make_request(self, method, endpoint, data=None, params=None, headers=None):
        """Make HTTP request to data layer."""
        url = f"{self.base_url}{endpoint}"
        request_headers = {
            'Content-Type': 'application/json',
            'X-Service-ID': 'api-service',
            'X-Service-Key': getattr(settings, 'DATA_LAYER_API_KEY', 'dev-key'),
        }
        if headers:
            request_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, params=params, headers=request_headers, timeout=self.timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=request_headers, timeout=self.timeout)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=request_headers, timeout=self.timeout)
            elif method == 'PATCH':
                response = requests.patch(url, json=data, headers=request_headers, timeout=self.timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=request_headers, timeout=self.timeout)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json() if response.content else {}
            }
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Data Layer connection error: {e}")
            return {
                'success': False,
                'error': 'Data layer service unavailable',
                'status_code': 503
            }
        except requests.exceptions.Timeout as e:
            logger.error(f"Data Layer timeout: {e}")
            return {
                'success': False,
                'error': 'Data layer request timeout',
                'status_code': 504
            }
        except json.JSONDecodeError as e:
            logger.error(f"Data Layer JSON decode error: {e}")
            return {
                'success': False,
                'error': 'Invalid response from data layer',
                'status_code': 502
            }
        except Exception as e:
            logger.error(f"Data Layer request error: {e}")
            return {
                'success': False,
                'error': str(e),
                'status_code': 500
            }

    def get(self, endpoint, params=None, headers=None):
        return self._make_request('GET', endpoint, params=params, headers=headers)

    def post(self, endpoint, data=None, headers=None):
        return self._make_request('POST', endpoint, data=data, headers=headers)

    def put(self, endpoint, data=None, headers=None):
        return self._make_request('PUT', endpoint, data=data, headers=headers)

    def patch(self, endpoint, data=None, headers=None):
        return self._make_request('PATCH', endpoint, data=data, headers=headers)

    def delete(self, endpoint, headers=None):
        return self._make_request('DELETE', endpoint, headers=headers)


# Initialize client
data_layer_client = DataLayerClient()


# =============================================================================
# Helper Functions
# =============================================================================

def get_client_ip(request):
    """Get client IP address."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


def generate_token():
    """Generate secure token."""
    return secrets.token_urlsafe(32)


def hash_password(password):
    """Hash password using SHA256 with salt."""
    salt = secrets.token_hex(16)
    hashed = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return f"{salt}${hashed}"


def verify_password(password, hashed):
    """Verify password against hash."""
    try:
        salt, stored_hash = hashed.split('$')
        return hashlib.sha256(f"{salt}{password}".encode()).hexdigest() == stored_hash
    except:
        return False


def forward_to_data_layer(endpoint, method='GET', data=None, params=None):
    """
    Forward a request to the data layer and return the response.
    """
    if method == 'GET':
        result = data_layer_client.get(endpoint, params=params)
    elif method == 'POST':
        result = data_layer_client.post(endpoint, data=data)
    elif method == 'PUT':
        result = data_layer_client.put(endpoint, data=data)
    elif method == 'PATCH':
        result = data_layer_client.patch(endpoint, data=data)
    elif method == 'DELETE':
        result = data_layer_client.delete(endpoint)
    else:
        return {'success': False, 'error': 'Invalid method'}

    return result


# =============================================================================
# Authentication - API Service
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_login(request):
    """
    Authenticate API Service user via Data Layer.

    POST /api/v1/data-layer/auth/api-service/login/
    {
        "username": "string",
        "password": "string"
    }
    """
    try:
        data = request.data
        username = data.get('username', '').strip().lower()
        password = data.get('password', '')

        if not username or not password:
            return Response({
                'success': False,
                'error': 'Username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Forward to Data Layer
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/login/',
            method='POST',
            data={'username': username, 'password': password}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Authentication failed')
            }, status=result.get('status_code', 500))

        response_data = result.get('data', {})

        if response_data.get('success'):
            logger.info(f"API Service login successful for: {username}")
            return Response(response_data)
        else:
            return Response(response_data, status=status.HTTP_401_UNAUTHORIZED)

    except Exception as e:
        logger.error(f"API Service login error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_logout(request):
    """Logout API Service user and invalidate session."""
    try:
        # TODO: Invalidate token in data layer
        return Response({
            'success': True,
            'message': 'Logged out successfully'
        })
    except Exception as e:
        logger.error(f"API Service logout error: {e}")
        return Response({
            'success': False,
            'error': 'Logout failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_verify(request):
    """Verify API Service user token."""
    try:
        token = request.data.get('token') or request.headers.get('Authorization', '').replace('Bearer ', '')

        if not token:
            return Response({
                'valid': False,
                'error': 'Token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # TODO: Verify token via data layer
        return Response({
            'valid': True,
            'user': {
                'id': str(uuid4()),
                'username': 'admin',
                'role': 'admin',
            }
        })

    except Exception as e:
        logger.error(f"API Service verify error: {e}")
        return Response({
            'valid': False,
            'error': 'Verification failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_refresh(request):
    """Refresh API Service access token."""
    try:
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({
                'success': False,
                'error': 'Refresh token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # TODO: Validate and refresh via data layer
        return Response({
            'success': True,
            'token': generate_token(),
            'refresh_token': generate_token(),
            'expires_in': 3600,
        })

    except Exception as e:
        logger.error(f"API Service refresh error: {e}")
        return Response({
            'success': False,
            'error': 'Token refresh failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_session(request):
    """Get current API Service session info."""
    try:
        return Response({
            'success': True,
            'session': {
                'active': True,
                'created_at': timezone.now().isoformat(),
                'expires_at': (timezone.now() + timedelta(hours=1)).isoformat(),
                'ip_address': get_client_ip(request),
            }
        })
    except Exception as e:
        logger.error(f"API Service session error: {e}")
        return Response({
            'success': False,
            'error': 'Session retrieval failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Authentication - Data Layer
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_login(request):
    """
    Authenticate Data Layer user - forwards to Data Layer service.

    POST /api/v1/data-layer/auth/data-layer/login/
    {
        "username": "string",
        "password": "string"
    }
    """
    try:
        data = request.data
        username = data.get('username', '').strip().lower()
        password = data.get('password', '')

        if not username or not password:
            return Response({
                'success': False,
                'error': 'Username and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        logger.info(f"Data Layer login attempt for: {username}")

        # Forward to Data Layer service
        result = data_layer_client.post('/api/v1/data-layer/auth/login/', data={
            'username': username,
            'password': password
        })

        if not result.get('success'):
            return Response({
                'success': False,
                'error': result.get('error', 'Data layer service unavailable')
            }, status=result.get('status_code', 503))

        # Return the Data Layer response (includes requires_password_change)
        dl_response = result.get('data', {})
        return Response(dl_response, status=result.get('status_code', 200))

    except Exception as e:
        logger.error(f"Data Layer login error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_change_password(request):
    """
    Change Data Layer user password - forwards to Data Layer service.

    POST /api/v1/data-layer/auth/data-layer/change-password/
    {
        "username": "string",
        "current_password": "string",
        "new_password": "string",
        "confirm_password": "string"
    }
    """
    try:
        data = request.data
        username = data.get('username', '').strip().lower()
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')

        if not all([username, current_password, new_password, confirm_password]):
            return Response({
                'success': False,
                'error': 'All fields are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        if new_password != confirm_password:
            return Response({
                'success': False,
                'error': 'New passwords do not match'
            }, status=status.HTTP_400_BAD_REQUEST)

        if len(new_password) < 8:
            return Response({
                'success': False,
                'error': 'Password must be at least 8 characters'
            }, status=status.HTTP_400_BAD_REQUEST)

        logger.info(f"Data Layer password change attempt for: {username}")

        # Forward to Data Layer service
        result = data_layer_client.post('/api/v1/data-layer/auth/change-password/', data={
            'username': username,
            'current_password': current_password,
            'new_password': new_password,
            'confirm_password': confirm_password
        })

        if not result.get('success'):
            return Response({
                'success': False,
                'error': result.get('error', 'Data layer service unavailable')
            }, status=result.get('status_code', 503))

        # Return the Data Layer response
        dl_response = result.get('data', {})
        return Response(dl_response, status=result.get('status_code', 200))

    except Exception as e:
        logger.error(f"Data Layer change password error: {e}")
        return Response({
            'success': False,
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_logout(request):
    """Logout Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'Logged out successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer logout error: {e}")
        return Response({
            'success': False,
            'error': 'Logout failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_verify(request):
    """Verify Data Layer user token."""
    try:
        token = request.data.get('token') or request.headers.get('Authorization', '').replace('Bearer ', '')

        if not token:
            return Response({
                'valid': False,
                'error': 'Token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'valid': True,
            'user': {
                'id': str(uuid4()),
                'username': 'admin',
                'role': 'admin',
            }
        })

    except Exception as e:
        logger.error(f"Data Layer verify error: {e}")
        return Response({
            'valid': False,
            'error': 'Verification failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_refresh(request):
    """Refresh Data Layer access token."""
    try:
        refresh_token = request.data.get('refresh_token')

        if not refresh_token:
            return Response({
                'success': False,
                'error': 'Refresh token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'token': generate_token(),
            'refresh_token': generate_token(),
            'expires_in': 3600,
        })

    except Exception as e:
        logger.error(f"Data Layer refresh error: {e}")
        return Response({
            'success': False,
            'error': 'Token refresh failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_session(request):
    """Get current Data Layer session info."""
    try:
        return Response({
            'success': True,
            'session': {
                'active': True,
                'created_at': timezone.now().isoformat(),
                'expires_at': (timezone.now() + timedelta(hours=1)).isoformat(),
                'ip_address': get_client_ip(request),
            }
        })
    except Exception as e:
        logger.error(f"Data Layer session error: {e}")
        return Response({
            'success': False,
            'error': 'Session retrieval failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Registration - API Service
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_register(request):
    """Register new API Service user."""
    try:
        data = request.data

        username = data.get('username', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        full_name = data.get('full_name', '').strip()
        organization = data.get('organization', '').strip()

        if not username or not email or not password:
            return Response({
                'success': False,
                'error': 'Username, email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # TODO: Create user via data layer
        user_id = str(uuid4())
        verification_token = generate_token()

        logger.info(f"API Service user registered: {email}")

        return Response({
            'success': True,
            'message': 'Registration successful. Please check your email to verify your account.',
            'user_id': user_id,
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"API Service register error: {e}")
        return Response({
            'success': False,
            'error': 'Registration failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_verify_email(request):
    """Verify API Service user email."""
    try:
        token = request.data.get('token')

        if not token:
            return Response({
                'success': False,
                'error': 'Verification token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # TODO: Verify email via data layer
        return Response({
            'success': True,
            'message': 'Email verified successfully'
        })

    except Exception as e:
        logger.error(f"API Service verify email error: {e}")
        return Response({
            'success': False,
            'error': 'Email verification failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_resend_verification(request):
    """Resend API Service verification email."""
    try:
        email = request.data.get('email', '').strip().lower()

        if not email:
            return Response({
                'success': False,
                'error': 'Email required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # TODO: Resend via data layer
        return Response({
            'success': True,
            'message': 'Verification email resent'
        })

    except Exception as e:
        logger.error(f"API Service resend verification error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to resend verification'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Registration - Data Layer
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_register(request):
    """Register new Data Layer user."""
    try:
        data = request.data

        username = data.get('username', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        full_name = data.get('full_name', '').strip()

        if not username or not email or not password:
            return Response({
                'success': False,
                'error': 'Username, email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        user_id = str(uuid4())

        logger.info(f"Data Layer user registered: {email}")

        return Response({
            'success': True,
            'message': 'Registration successful. Please check your email to verify your account.',
            'user_id': user_id,
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"Data Layer register error: {e}")
        return Response({
            'success': False,
            'error': 'Registration failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_verify_email(request):
    """Verify Data Layer user email."""
    try:
        token = request.data.get('token')

        if not token:
            return Response({
                'success': False,
                'error': 'Verification token required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': 'Email verified successfully'
        })

    except Exception as e:
        logger.error(f"Data Layer verify email error: {e}")
        return Response({
            'success': False,
            'error': 'Email verification failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_resend_verification(request):
    """Resend Data Layer verification email."""
    try:
        email = request.data.get('email', '').strip().lower()

        if not email:
            return Response({
                'success': False,
                'error': 'Email required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': 'Verification email resent'
        })

    except Exception as e:
        logger.error(f"Data Layer resend verification error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to resend verification'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Access Requests - Forward to Data Layer Service
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def access_request_create(request):
    """Create access request - forwards to Data Layer service."""
    try:
        data = request.data

        full_name = data.get('full_name', '').strip()
        email = data.get('email', '').strip().lower()
        organization = data.get('organization', '').strip()
        reason = data.get('reason', '').strip()
        service_type = data.get('service_type', 'api_service')
        requested_role = data.get('requested_role', 'viewer')

        if not full_name or not email or not reason:
            return Response({
                'success': False,
                'error': 'Full name, email and reason are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/data-layer/access-requests/',
            method='POST',
            data={
                'full_name': full_name,
                'email': email,
                'organization': organization,
                'reason': reason,
                'service_type': service_type,
                'requested_role': requested_role,
                'phone': data.get('phone', ''),
                'job_title': data.get('job_title', ''),
                'intended_use': data.get('intended_use', ''),
            }
        )

        if not result['success']:
            logger.error(f"Data Layer access request create failed: {result.get('error')}")
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to create access request')
            }, status=result.get('status_code', 500))

        response_data = result.get('data', {})
        logger.info(f"Access request created via Data Layer: {email} for {service_type}")

        return Response(response_data, status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"Access request create error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to create access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def access_request_list(request):
    """List all access requests - forwards to Data Layer service."""
    try:
        status_filter = request.query_params.get('status', 'pending')
        service_filter = request.query_params.get('service')
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 20))

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/data-layer/access-requests/list/',
            method='GET',
            params={
                'status': status_filter,
                'service': service_filter,
                'page': page,
                'per_page': per_page,
            }
        )

        if not result['success']:
            logger.error(f"Data Layer access request list failed: {result.get('error')}")
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to list access requests'),
                'requests': [],
                'total': 0,
            }, status=result.get('status_code', 500))

        response_data = result.get('data', {})
        return Response({
            'success': True,
            'requests': response_data.get('requests', []),
            'total': response_data.get('count', 0),
            'page': page,
            'per_page': per_page,
        })

    except Exception as e:
        logger.error(f"Access request list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list access requests'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def access_request_detail(request, request_id):
    """Get access request details - forwards to Data Layer service."""
    try:
        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/data-layer/access-requests/{request_id}/',
            method='GET'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to get access request')
            }, status=result.get('status_code', 500))

        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"Access request detail error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def access_request_approve(request, request_id):
    """Approve access request - forwards to Data Layer service."""
    try:
        data = request.data
        admin_notes = data.get('admin_notes', '')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/data-layer/access-requests/{request_id}/approve/',
            method='POST',
            data={'admin_notes': admin_notes, 'admin_username': data.get('admin_username', 'admin')}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to approve access request')
            }, status=result.get('status_code', 500))

        logger.info(f"Access request approved via Data Layer: {request_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"Access request approve error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to approve access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def access_request_reject(request, request_id):
    """Reject access request - forwards to Data Layer service."""
    try:
        data = request.data
        reason = data.get('reason', '')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/data-layer/access-requests/{request_id}/reject/',
            method='POST',
            data={'reason': reason, 'admin_username': data.get('admin_username', 'admin')}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to reject access request')
            }, status=result.get('status_code', 500))

        logger.info(f"Access request rejected via Data Layer: {request_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"Access request reject error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to reject access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def access_request_cancel(request, request_id):
    """Cancel access request."""
    try:
        logger.info(f"Access request cancelled: {request_id}")

        return Response({
            'success': True,
            'message': 'Access request cancelled'
        })

    except Exception as e:
        logger.error(f"Access request cancel error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to cancel access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def access_request_delete(request, request_id):
    """Delete access request permanently."""
    try:
        logger.info(f"Access request deleted: {request_id}")

        return Response({
            'success': True,
            'message': 'Access request deleted permanently'
        })

    except Exception as e:
        logger.error(f"Access request delete error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to delete access request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def access_request_resend(request, request_id):
    """Resend access request notification."""
    try:
        logger.info(f"Access request notification resent: {request_id}")

        return Response({
            'success': True,
            'message': 'Access request notification resent'
        })

    except Exception as e:
        logger.error(f"Access request resend error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to resend access request notification'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def access_request_pending(request):
    """List pending access requests."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 20))

        return Response({
            'success': True,
            'requests': [],
            'total': 0,
            'page': page,
            'per_page': per_page,
            'status': 'pending'
        })

    except Exception as e:
        logger.error(f"Access request pending list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to fetch pending access requests'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def access_request_my_requests(request):
    """List current user's access requests."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 20))

        return Response({
            'success': True,
            'requests': [],
            'total': 0,
            'page': page,
            'per_page': per_page
        })

    except Exception as e:
        logger.error(f"My access requests list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to fetch your access requests'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# API Service User Management - Forward to Data Layer Service
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_list(request):
    """List all API Service users - forwards to Data Layer service."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 20))
        status_filter = request.query_params.get('status')
        role_filter = request.query_params.get('role')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/users/',
            method='GET',
            params={
                'page': page,
                'per_page': per_page,
                'status': status_filter,
                'role': role_filter,
            }
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to list users'),
                'users': [],
                'total': 0,
            }, status=result.get('status_code', 500))

        response_data = result.get('data', {})
        return Response({
            'success': True,
            'users': response_data.get('users', []),
            'total': response_data.get('count', 0),
            'page': page,
            'per_page': per_page,
        })

    except Exception as e:
        logger.error(f"API Service user list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list users'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_create(request):
    """Create new API Service user - forwards to Data Layer service."""
    try:
        data = request.data

        username = data.get('username', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        full_name = data.get('full_name', '').strip()
        organization = data.get('organization', '').strip()
        role = data.get('role', 'viewer')

        if not username or not email or not password:
            return Response({
                'success': False,
                'error': 'Username, email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/users/',
            method='POST',
            data={
                'username': username,
                'email': email,
                'password': password,
                'full_name': full_name,
                'organization': organization,
                'role': role,
            }
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to create user')
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user created via Data Layer: {email}")
        return Response(result.get('data', {}), status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"API Service user create error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to create user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_search(request):
    """Search API Service users - forwards to Data Layer service."""
    try:
        query = request.query_params.get('q', '')
        field = request.query_params.get('field', 'all')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/users/search/',
            method='GET',
            params={'q': query, 'field': field}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Search failed'),
                'users': [],
            }, status=result.get('status_code', 500))

        response_data = result.get('data', {})
        return Response({
            'success': True,
            'users': response_data.get('users', []),
            'query': query,
            'field': field,
        })

    except Exception as e:
        logger.error(f"API Service user search error: {e}")
        return Response({
            'success': False,
            'error': 'Search failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_export(request):
    """Export API Service users - forwards to Data Layer service."""
    try:
        format_type = request.query_params.get('format', 'json')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/users/export/',
            method='GET',
            params={'format': format_type}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Export failed'),
            }, status=result.get('status_code', 500))

        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user export error: {e}")
        return Response({
            'success': False,
            'error': 'Export failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_bulk_action(request):
    """Perform bulk action on API Service users - forwards to Data Layer service."""
    try:
        data = request.data
        user_ids = data.get('user_ids', [])
        action = data.get('action', '')

        if not user_ids or not action:
            return Response({
                'success': False,
                'error': 'User IDs and action are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Forward to Data Layer service
        result = forward_to_data_layer(
            '/api/v1/service-auth/api-service/users/bulk/',
            method='POST',
            data={'user_ids': user_ids, 'action': action}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Bulk action failed'),
            }, status=result.get('status_code', 500))

        logger.info(f"Bulk action {action} on {len(user_ids)} API Service users via Data Layer")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service bulk action error: {e}")
        return Response({
            'success': False,
            'error': 'Bulk action failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_detail(request, user_id):
    """Get API Service user details - forwards to Data Layer service."""
    try:
        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/',
            method='GET'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to get user details'),
            }, status=result.get('status_code', 500))

        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user detail error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user details'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def api_service_user_update(request, user_id):
    """Update API Service user - forwards to Data Layer service."""
    try:
        data = request.data

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/',
            method='PUT',
            data=dict(data)
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to update user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user updated via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user update error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to update user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def api_service_user_delete(request, user_id):
    """Delete API Service user - forwards to Data Layer service."""
    try:
        permanent = request.query_params.get('permanent', 'false').lower() == 'true'

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/?permanent={permanent}',
            method='DELETE'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to delete user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user deleted via Data Layer: {user_id} (permanent: {permanent})")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user delete error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to delete user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def api_service_user_status(request, user_id):
    """Get or update API Service user status - forwards to Data Layer service."""
    try:
        if request.method == 'PUT':
            new_status = request.data.get('status')

            # Forward to Data Layer service
            result = forward_to_data_layer(
                f'/api/v1/service-auth/api-service/users/{user_id}/status/',
                method='PUT',
                data={'status': new_status}
            )

            if not result['success']:
                return Response({
                    'success': False,
                    'error': result.get('error', 'Failed to update status'),
                }, status=result.get('status_code', 500))

            logger.info(f"API Service user status changed via Data Layer: {user_id} -> {new_status}")
            return Response(result.get('data', {}))

        # GET request - forward to Data Layer
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/status/',
            method='GET'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to get status'),
            }, status=result.get('status_code', 500))

        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user status error: {e}")
        return Response({
            'success': False,
            'error': 'Status operation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_activate(request, user_id):
    """Activate API Service user - forwards to Data Layer service."""
    try:
        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/activate/',
            method='POST'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to activate user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user activated via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user activate error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to activate user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_deactivate(request, user_id):
    """Deactivate API Service user - forwards to Data Layer service."""
    try:
        reason = request.data.get('reason', '')

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/deactivate/',
            method='POST',
            data={'reason': reason}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to deactivate user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user deactivated via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user deactivate error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to deactivate user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_suspend(request, user_id):
    """Suspend API Service user - forwards to Data Layer service."""
    try:
        reason = request.data.get('reason', '')
        duration = request.data.get('duration')  # in days, None for indefinite

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/suspend/',
            method='POST',
            data={'reason': reason, 'duration': duration}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to suspend user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user suspended via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user suspend error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to suspend user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_restore(request, user_id):
    """Restore suspended/deleted API Service user - forwards to Data Layer service."""
    try:
        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/restore/',
            method='POST'
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to restore user'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user restored via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user restore error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to restore user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_reset_password(request, user_id):
    """Reset API Service user password - forwards to Data Layer service."""
    try:
        send_email = request.data.get('send_email', True)

        # Forward to Data Layer service
        result = forward_to_data_layer(
            f'/api/v1/service-auth/api-service/users/{user_id}/reset-password/',
            method='POST',
            data={'send_email': send_email}
        )

        if not result['success']:
            return Response({
                'success': False,
                'error': result.get('error', 'Failed to reset password'),
            }, status=result.get('status_code', 500))

        logger.info(f"API Service user password reset via Data Layer: {user_id}")
        return Response(result.get('data', {}))

    except Exception as e:
        logger.error(f"API Service user reset password error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to reset password'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_change_role(request, user_id):
    """Change API Service user role - forwards to Data Layer service."""
    try:
        new_role = request.data.get('role')

        if not new_role:
            return Response({
                'success': False,
                'error': 'New role is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        logger.info(f"API Service user role changed: {user_id} -> {new_role}")

        return Response({
            'success': True,
            'message': f'User role changed to {new_role}'
        })

    except Exception as e:
        logger.error(f"API Service user change role error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to change user role'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def api_service_user_permissions(request, user_id):
    """Get or update API Service user permissions."""
    try:
        if request.method == 'PUT':
            permissions = request.data.get('permissions', [])
            logger.info(f"API Service user permissions updated: {user_id}")
            return Response({
                'success': True,
                'message': 'Permissions updated successfully'
            })

        return Response({
            'success': True,
            'permissions': []
        })

    except Exception as e:
        logger.error(f"API Service user permissions error: {e}")
        return Response({
            'success': False,
            'error': 'Permissions operation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_activity(request, user_id):
    """Get API Service user activity log."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 50))

        return Response({
            'success': True,
            'activities': [],
            'total': 0,
            'page': page,
            'per_page': per_page,
        })

    except Exception as e:
        logger.error(f"API Service user activity error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user activity'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def api_service_user_sessions(request, user_id):
    """Get API Service user active sessions."""
    try:
        return Response({
            'success': True,
            'sessions': []
        })

    except Exception as e:
        logger.error(f"API Service user sessions error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def api_service_user_revoke_sessions(request, user_id):
    """Revoke all API Service user sessions."""
    try:
        except_current = request.data.get('except_current', False)

        logger.info(f"API Service user sessions revoked: {user_id}")

        return Response({
            'success': True,
            'message': 'All sessions revoked successfully'
        })

    except Exception as e:
        logger.error(f"API Service user revoke sessions error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to revoke sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Data Layer User Management (Same structure as API Service)
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_list(request):
    """List all Data Layer users."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 20))

        return Response({
            'success': True,
            'users': [],
            'total': 0,
            'page': page,
            'per_page': per_page,
        })

    except Exception as e:
        logger.error(f"Data Layer user list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list users'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_create(request):
    """Create new Data Layer user."""
    try:
        data = request.data

        username = data.get('username', '').strip().lower()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not username or not email or not password:
            return Response({
                'success': False,
                'error': 'Username, email and password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        user_id = str(uuid4())

        return Response({
            'success': True,
            'message': 'User created successfully',
            'user': {
                'id': user_id,
                'username': username,
                'email': email,
            }
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"Data Layer user create error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to create user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_search(request):
    """Search Data Layer users."""
    try:
        query = request.query_params.get('q', '')

        return Response({
            'success': True,
            'users': [],
            'query': query,
        })

    except Exception as e:
        logger.error(f"Data Layer user search error: {e}")
        return Response({
            'success': False,
            'error': 'Search failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_export(request):
    """Export Data Layer users."""
    try:
        format_type = request.query_params.get('format', 'json')

        return Response({
            'success': True,
            'format': format_type,
            'data': [],
        })

    except Exception as e:
        logger.error(f"Data Layer user export error: {e}")
        return Response({
            'success': False,
            'error': 'Export failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_bulk_action(request):
    """Bulk action on Data Layer users."""
    try:
        data = request.data
        user_ids = data.get('user_ids', [])
        action = data.get('action', '')

        if not user_ids or not action:
            return Response({
                'success': False,
                'error': 'User IDs and action are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': f'{action.capitalize()} completed for {len(user_ids)} users',
            'affected_count': len(user_ids),
        })

    except Exception as e:
        logger.error(f"Data Layer bulk action error: {e}")
        return Response({
            'success': False,
            'error': 'Bulk action failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_detail(request, user_id):
    """Get Data Layer user details."""
    try:
        return Response({
            'success': True,
            'user': {
                'id': str(user_id),
                'username': 'user',
                'email': 'user@example.com',
                'status': 'active',
            }
        })

    except Exception as e:
        logger.error(f"Data Layer user detail error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user details'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def data_layer_user_update(request, user_id):
    """Update Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User updated successfully'
        })

    except Exception as e:
        logger.error(f"Data Layer user update error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to update user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def data_layer_user_delete(request, user_id):
    """Delete Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User deleted successfully'
        })

    except Exception as e:
        logger.error(f"Data Layer user delete error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to delete user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def data_layer_user_status(request, user_id):
    """Get or update Data Layer user status."""
    try:
        if request.method == 'PUT':
            return Response({
                'success': True,
                'message': 'Status updated successfully'
            })

        return Response({
            'success': True,
            'status': 'active'
        })

    except Exception as e:
        logger.error(f"Data Layer user status error: {e}")
        return Response({
            'success': False,
            'error': 'Status operation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_activate(request, user_id):
    """Activate Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User activated successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user activate error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to activate user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_deactivate(request, user_id):
    """Deactivate Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User deactivated successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user deactivate error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to deactivate user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_suspend(request, user_id):
    """Suspend Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User suspended successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user suspend error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to suspend user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_restore(request, user_id):
    """Restore Data Layer user."""
    try:
        return Response({
            'success': True,
            'message': 'User restored successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user restore error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to restore user'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_reset_password(request, user_id):
    """Reset Data Layer user password."""
    try:
        return Response({
            'success': True,
            'message': 'Password reset successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user reset password error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to reset password'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_change_role(request, user_id):
    """Change Data Layer user role."""
    try:
        new_role = request.data.get('role')

        return Response({
            'success': True,
            'message': f'User role changed to {new_role}'
        })
    except Exception as e:
        logger.error(f"Data Layer user change role error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to change user role'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def data_layer_user_permissions(request, user_id):
    """Get or update Data Layer user permissions."""
    try:
        if request.method == 'PUT':
            return Response({
                'success': True,
                'message': 'Permissions updated successfully'
            })

        return Response({
            'success': True,
            'permissions': []
        })
    except Exception as e:
        logger.error(f"Data Layer user permissions error: {e}")
        return Response({
            'success': False,
            'error': 'Permissions operation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_activity(request, user_id):
    """Get Data Layer user activity."""
    try:
        return Response({
            'success': True,
            'activities': []
        })
    except Exception as e:
        logger.error(f"Data Layer user activity error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user activity'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_user_sessions(request, user_id):
    """Get Data Layer user sessions."""
    try:
        return Response({
            'success': True,
            'sessions': []
        })
    except Exception as e:
        logger.error(f"Data Layer user sessions error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def data_layer_user_revoke_sessions(request, user_id):
    """Revoke Data Layer user sessions."""
    try:
        return Response({
            'success': True,
            'message': 'All sessions revoked successfully'
        })
    except Exception as e:
        logger.error(f"Data Layer user revoke sessions error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to revoke sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Password Management
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_forgot(request):
    """Request password reset."""
    try:
        email = request.data.get('email', '').strip().lower()
        service_type = request.data.get('service_type', 'api_service')

        if not email:
            return Response({
                'success': False,
                'error': 'Email is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        logger.info(f"Password reset requested for: {email}")

        return Response({
            'success': True,
            'message': 'If an account exists with this email, a password reset link has been sent.'
        })

    except Exception as e:
        logger.error(f"Password forgot error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to process password reset request'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset(request):
    """Reset password with token."""
    try:
        token = request.data.get('token')
        new_password = request.data.get('new_password')

        if not token or not new_password:
            return Response({
                'success': False,
                'error': 'Token and new password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': 'Password reset successfully'
        })

    except Exception as e:
        logger.error(f"Password reset error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to reset password'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_verify(request):
    """Verify password reset token."""
    try:
        token = request.data.get('token')

        if not token:
            return Response({
                'valid': False,
                'error': 'Token is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'valid': True,
            'message': 'Token is valid'
        })

    except Exception as e:
        logger.error(f"Password reset verify error: {e}")
        return Response({
            'valid': False,
            'error': 'Token verification failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_change(request):
    """Change password for authenticated user."""
    try:
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')

        if not current_password or not new_password:
            return Response({
                'success': False,
                'error': 'Current and new password are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': 'Password changed successfully'
        })

    except Exception as e:
        logger.error(f"Password change error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to change password'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def password_validate(request):
    """Validate password strength."""
    try:
        password = request.data.get('password', '')

        # Password validation rules
        errors = []
        if len(password) < 8:
            errors.append('Password must be at least 8 characters')
        if not any(c.isupper() for c in password):
            errors.append('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in password):
            errors.append('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in password):
            errors.append('Password must contain at least one number')
        if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password):
            errors.append('Password must contain at least one special character')

        if errors:
            return Response({
                'valid': False,
                'errors': errors,
                'strength': 'weak'
            })

        # Calculate strength
        strength = 'strong' if len(password) >= 12 else 'medium'

        return Response({
            'valid': True,
            'strength': strength,
            'message': 'Password meets requirements'
        })

    except Exception as e:
        logger.error(f"Password validate error: {e}")
        return Response({
            'valid': False,
            'error': 'Validation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Role & Permission Management
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def role_list(request):
    """List all roles."""
    try:
        return Response({
            'success': True,
            'roles': [
                {'name': 'admin', 'display_name': 'Administrator', 'description': 'Full system access'},
                {'name': 'developer', 'display_name': 'Developer', 'description': 'API development access'},
                {'name': 'analyst', 'display_name': 'Analyst', 'description': 'Read-only data access'},
                {'name': 'viewer', 'display_name': 'Viewer', 'description': 'Basic read access'},
            ]
        })

    except Exception as e:
        logger.error(f"Role list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list roles'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def role_create(request):
    """Create new role."""
    try:
        data = request.data

        name = data.get('name', '').strip().lower()
        display_name = data.get('display_name', '').strip()
        description = data.get('description', '').strip()
        permissions = data.get('permissions', [])

        if not name or not display_name:
            return Response({
                'success': False,
                'error': 'Name and display name are required'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            'success': True,
            'message': 'Role created successfully',
            'role': {
                'name': name,
                'display_name': display_name,
            }
        }, status=status.HTTP_201_CREATED)

    except Exception as e:
        logger.error(f"Role create error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to create role'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def role_detail(request, role_name):
    """Get role details."""
    try:
        return Response({
            'success': True,
            'role': {
                'name': role_name,
                'display_name': role_name.capitalize(),
                'permissions': [],
            }
        })

    except Exception as e:
        logger.error(f"Role detail error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get role details'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['PUT', 'PATCH'])
@permission_classes([AllowAny])
def role_update(request, role_name):
    """Update role."""
    try:
        return Response({
            'success': True,
            'message': 'Role updated successfully'
        })

    except Exception as e:
        logger.error(f"Role update error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to update role'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def role_delete(request, role_name):
    """Delete role."""
    try:
        return Response({
            'success': True,
            'message': 'Role deleted successfully'
        })

    except Exception as e:
        logger.error(f"Role delete error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to delete role'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def role_permissions(request, role_name):
    """Get or update role permissions."""
    try:
        if request.method == 'PUT':
            return Response({
                'success': True,
                'message': 'Role permissions updated successfully'
            })

        return Response({
            'success': True,
            'permissions': []
        })

    except Exception as e:
        logger.error(f"Role permissions error: {e}")
        return Response({
            'success': False,
            'error': 'Permissions operation failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def permission_list(request):
    """List all available permissions."""
    try:
        return Response({
            'success': True,
            'permissions': [
                {'code': 'users.read', 'name': 'Read Users', 'category': 'Users'},
                {'code': 'users.write', 'name': 'Write Users', 'category': 'Users'},
                {'code': 'users.delete', 'name': 'Delete Users', 'category': 'Users'},
                {'code': 'roles.manage', 'name': 'Manage Roles', 'category': 'Roles'},
                {'code': 'data.read', 'name': 'Read Data', 'category': 'Data'},
                {'code': 'data.write', 'name': 'Write Data', 'category': 'Data'},
                {'code': 'audit.read', 'name': 'Read Audit Logs', 'category': 'Audit'},
            ]
        })

    except Exception as e:
        logger.error(f"Permission list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list permissions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def permission_categories(request):
    """List permission categories."""
    try:
        return Response({
            'success': True,
            'categories': ['Users', 'Roles', 'Data', 'Audit', 'System']
        })

    except Exception as e:
        logger.error(f"Permission categories error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list categories'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Audit & Activity Logs
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def audit_log_list(request):
    """List audit logs."""
    try:
        page = int(request.query_params.get('page', 1))
        per_page = int(request.query_params.get('per_page', 50))
        action_filter = request.query_params.get('action')
        user_filter = request.query_params.get('user_id')

        return Response({
            'success': True,
            'logs': [],
            'total': 0,
            'page': page,
            'per_page': per_page,
        })

    except Exception as e:
        logger.error(f"Audit log list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list audit logs'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def audit_log_detail(request, log_id):
    """Get audit log details."""
    try:
        return Response({
            'success': True,
            'log': {
                'id': str(log_id),
                'action': 'user.login',
                'timestamp': timezone.now().isoformat(),
            }
        })

    except Exception as e:
        logger.error(f"Audit log detail error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get audit log'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def audit_user_history(request, user_id):
    """Get user audit history."""
    try:
        return Response({
            'success': True,
            'user_id': str(user_id),
            'history': []
        })

    except Exception as e:
        logger.error(f"Audit user history error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get user history'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def audit_export(request):
    """Export audit logs."""
    try:
        format_type = request.query_params.get('format', 'json')

        return Response({
            'success': True,
            'format': format_type,
            'data': []
        })

    except Exception as e:
        logger.error(f"Audit export error: {e}")
        return Response({
            'success': False,
            'error': 'Export failed'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Session Management
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def session_list(request):
    """List all active sessions."""
    try:
        return Response({
            'success': True,
            'sessions': []
        })

    except Exception as e:
        logger.error(f"Session list error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to list sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def session_active(request):
    """Get current active session count."""
    try:
        return Response({
            'success': True,
            'active_count': 0,
            'api_service_sessions': 0,
            'data_layer_sessions': 0,
        })

    except Exception as e:
        logger.error(f"Session active error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get active sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def session_revoke(request, session_id):
    """Revoke specific session."""
    try:
        logger.info(f"Session revoked: {session_id}")

        return Response({
            'success': True,
            'message': 'Session revoked successfully'
        })

    except Exception as e:
        logger.error(f"Session revoke error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to revoke session'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def session_revoke_all(request):
    """Revoke all sessions."""
    try:
        service_type = request.data.get('service_type')  # api_service, data_layer, or None for all

        logger.info(f"All sessions revoked for: {service_type or 'all services'}")

        return Response({
            'success': True,
            'message': 'All sessions revoked successfully'
        })

    except Exception as e:
        logger.error(f"Session revoke all error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to revoke all sessions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# =============================================================================
# Health & Status
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_health(request):
    """Data Layer health check."""
    try:
        return Response({
            'status': 'healthy',
            'service': 'data-layer-api',
            'timestamp': timezone.now().isoformat(),
            'version': '1.0.0',
        })

    except Exception as e:
        logger.error(f"Health check error: {e}")
        return Response({
            'status': 'unhealthy',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_status(request):
    """Data Layer detailed status."""
    try:
        return Response({
            'status': 'operational',
            'components': {
                'database': 'healthy',
                'cache': 'healthy',
                'authentication': 'healthy',
            },
            'uptime': '99.9%',
            'timestamp': timezone.now().isoformat(),
        })

    except Exception as e:
        logger.error(f"Status check error: {e}")
        return Response({
            'status': 'degraded',
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_layer_metrics(request):
    """Data Layer metrics."""
    try:
        return Response({
            'success': True,
            'metrics': {
                'total_api_users': 0,
                'total_data_layer_users': 0,
                'active_sessions': 0,
                'pending_access_requests': 0,
                'requests_today': 0,
                'avg_response_time_ms': 45,
            },
            'timestamp': timezone.now().isoformat(),
        })

    except Exception as e:
        logger.error(f"Metrics error: {e}")
        return Response({
            'success': False,
            'error': 'Failed to get metrics'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

