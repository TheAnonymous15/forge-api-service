# -*- coding: utf-8 -*-
"""
Core App - Views
================
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.core.cache import cache
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from pathlib import Path
import datetime
import requests
import logging
import json

from .auth import (
    verify_password, login_user, logout_user,
    require_auth, get_current_user, is_authenticated
)
from . import dl_client

logger = logging.getLogger(__name__)

# Data Layer URL
DATA_LAYER_URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')

# Cache key and timeout for country codes
COUNTRY_CODES_CACHE_KEY = 'country_codes_list'
COUNTRY_CODES_CACHE_TIMEOUT = 86400  # 24 hours


def fetch_country_codes_from_api():
    """Fetch country codes from restcountries.com API."""
    try:
        response = requests.get(
            'https://restcountries.com/v3.1/all?fields=name,cca2,idd,flag',
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        countries = []
        for country in data:
            # Get dial code
            idd = country.get('idd', {})
            root = idd.get('root', '')
            suffixes = idd.get('suffixes', [''])
            dial_code = f"{root}{suffixes[0]}" if root else ''

            if dial_code:  # Only include countries with dial codes
                countries.append({
                    'name': country.get('name', {}).get('common', ''),
                    'code': country.get('cca2', ''),
                    'dial_code': dial_code,
                    'flag': country.get('flag', ''),
                })

        # Sort by name
        countries.sort(key=lambda x: x['name'])
        return countries

    except Exception as e:
        logger.error(f"Failed to fetch country codes from API: {e}")
        return None


@api_view(['GET'])
@permission_classes([AllowAny])
def country_codes(request):
    """Return list of country codes with dial codes and flags.

    Fetches from restcountries.com API and caches for 24 hours.
    """
    # Try to get from cache first
    countries = cache.get(COUNTRY_CODES_CACHE_KEY)

    if not countries:
        # Fetch from external API
        countries = fetch_country_codes_from_api()

        if countries:
            # Cache the result
            cache.set(COUNTRY_CODES_CACHE_KEY, countries, COUNTRY_CODES_CACHE_TIMEOUT)
        else:
            # Return error if fetch failed
            return Response({
                'success': False,
                'error': 'Failed to fetch country codes. Please try again later.',
            }, status=503)

    return Response({
        'success': True,
        'countries': countries,
        'count': len(countries),
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Health check endpoint - JSON response."""
    return Response({
        'status': 'healthy',
        'service': 'ForgeForth Africa API',
        'version': '1.0.0',
        'environment': settings.DJANGO_ENV,
        'timestamp': datetime.datetime.now().isoformat(),
    })


@require_http_methods(["GET", "POST"])
def api_login(request):
    """Login page for API Service access."""
    # If already authenticated, redirect to docs
    if is_authenticated(request):
        next_url = request.session.pop('api_service_next', '/docs/')
        return redirect(next_url)

    error = None

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user_data = verify_password(username, password)
        if user_data:
            login_user(request, user_data)
            logger.info(f"API Service login successful for user: {username}")
            next_url = request.POST.get('next') or request.session.pop('api_service_next', '/docs/')
            return redirect(next_url)
        else:
            error = "Invalid username or password"
            logger.warning(f"API Service login failed for user: {username}")

    return render(request, 'core/auth/login.html', {
        'error': error,
        'next': request.GET.get('next', ''),
    })


def api_logout(request):
    """Logout from API Service."""
    logout_user(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('api-login')


# =============================================================================
# AJAX Authentication Endpoints (Frontend → API Service → Data Layer)
# =============================================================================

@csrf_exempt
@require_http_methods(["POST"])
def ajax_login(request):
    """
    AJAX login endpoint.
    Frontend calls this, we forward to Data Layer with signed request,
    verify Data Layer response, set session, return signed response to frontend.
    """
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not username or not password:
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Username and password are required'
            }), status=400)

        # Forward to Data Layer with signed request
        try:
            result = dl_client.post(
                '/api/v1/api-service/auth/login/',
                {'username': username, 'password': password}
            )
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        # If login successful and no password change required, set up session
        if result.get('success') and not result.get('requires_password_change'):
            user_data = result.get('user', {})
            login_user(request, user_data)
            logger.info(f"API Service AJAX login successful for user: {username}")

        # Return signed response to frontend
        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"AJAX login error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


@csrf_exempt
@require_http_methods(["POST"])
def ajax_change_password(request):
    """
    AJAX password change endpoint.
    Frontend calls this, we forward to Data Layer with signed request.
    """
    try:
        data = json.loads(request.body)

        # Forward to Data Layer with signed request
        try:
            result = dl_client.post('/api/v1/api-service/auth/change-password/', data)
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"AJAX password change error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


@csrf_exempt
@require_http_methods(["POST"])
def ajax_access_request(request):
    """
    AJAX access request endpoint for API Service.
    Frontend calls this, we forward to Data Layer with signed request.
    """
    try:
        data = json.loads(request.body)

        # Forward to Data Layer with signed request
        try:
            result = dl_client.post('/api/v1/api-service/access-requests/', data)
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"AJAX access request error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


# =============================================================================
# Data Layer Authentication (API Service forwards to Data Layer)
# =============================================================================

@csrf_exempt
@require_http_methods(["POST"])
def data_layer_ajax_login(request):
    """
    AJAX login endpoint for Data Layer access.
    Frontend calls API Service, we forward to Data Layer with signed request.
    """
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '')

        if not username or not password:
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Username and password are required'
            }), status=400)

        # Forward to Data Layer with signed request
        try:
            result = dl_client.post(
                '/api/v1/data-layer/auth/login/',
                {'username': username, 'password': password}
            )
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        # If login successful and no password change required, set up session
        if result.get('success') and not result.get('requires_password_change'):
            user_data = result.get('user', {})
            request.session['data_layer_authenticated'] = True
            request.session['data_layer_user_id'] = user_data.get('id', '')
            request.session['data_layer_username'] = user_data.get('username', '')
            request.session['data_layer_role'] = user_data.get('role', 'viewer')
            request.session['data_layer_name'] = user_data.get('full_name', '')
            logger.info(f"Data Layer AJAX login successful for user: {username}")

        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"Data Layer AJAX login error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


@csrf_exempt
@require_http_methods(["POST"])
def data_layer_ajax_change_password(request):
    """
    AJAX password change endpoint for Data Layer.
    Frontend calls API Service, we forward to Data Layer with signed request.
    """
    try:
        data = json.loads(request.body)

        try:
            result = dl_client.post('/api/v1/data-layer/auth/change-password/', data)
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"Data Layer password change error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


@csrf_exempt
@require_http_methods(["POST"])
def data_layer_ajax_access_request(request):
    """
    AJAX access request endpoint for Data Layer.
    Frontend calls API Service, we forward to Data Layer with signed request.
    """
    try:
        data = json.loads(request.body)

        try:
            result = dl_client.post('/api/v1/data-layer/access-requests/', data)
        except Exception as e:
            logger.error(f"Data Layer connection error: {e}")
            return JsonResponse(dl_client.sign_response({
                'success': False,
                'error': 'Service temporarily unavailable. Please try again.'
            }), status=503)

        return JsonResponse(dl_client.sign_response(result))

    except json.JSONDecodeError:
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'Invalid request format'
        }), status=400)
    except Exception as e:
        logger.error(f"Data Layer access request error: {e}")
        return JsonResponse(dl_client.sign_response({
            'success': False,
            'error': 'An unexpected error occurred'
        }), status=500)


# =============================================================================
# API root endpoint with service information.
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request):
    """API root endpoint with service information."""
    return Response({
        'service': 'ForgeForth Africa API Service',
        'version': '1.0.0',
        'description': 'Enterprise Talent Infrastructure Platform - Central API',
        'documentation': {
            'swagger': request.build_absolute_uri('/api/docs/'),
            'redoc': request.build_absolute_uri('/api/redoc/'),
            'schema': request.build_absolute_uri('/api/schema/'),
            'custom': request.build_absolute_uri('/docs/'),
        },
        'endpoints': {
            'health': request.build_absolute_uri('/health/'),
            'auth': request.build_absolute_uri('/api/v1/auth/'),
            'users': request.build_absolute_uri('/api/v1/users/'),
        },
    })


# =============================================================================
# Protected Views (require authentication)
# =============================================================================

@require_auth
def health_ui(request):
    """Health check with UI - requires authentication."""
    return render(request, 'core/health.html', {
        'service': 'ForgeForth Africa API',
        'version': '1.0.0',
        'environment': settings.DJANGO_ENV,
        'status': 'healthy',
        'timestamp': datetime.datetime.now().isoformat(),
        'user': get_current_user(request),
    })


@require_auth
def docs_view(request):
    """Serve the API documentation HTML - requires authentication."""
    return render(request, 'core/docs/index.html', {
        'service': 'ForgeForth Africa API',
        'version': '1.0.0',
        'environment': getattr(settings, 'DJANGO_ENV', 'development'),
        'user': get_current_user(request),
    })
