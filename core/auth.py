# -*- coding: utf-8 -*-
"""
API Service - Authentication Module
===================================
Secure access to API documentation and health dashboards.
Uses database-backed user authentication via Data Layer.
"""
import secrets
import logging
import requests
from functools import wraps
from django.conf import settings
from django.shortcuts import redirect
from django.contrib import messages

logger = logging.getLogger('api_service.auth')

# Data Layer API URL for authentication
DATA_LAYER_URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')


def verify_password(username: str, password: str) -> dict:
    """Verify username and password via Data Layer API."""
    try:
        response = requests.post(
            f"{DATA_LAYER_URL}/api/v1/service-auth/api-service/login/",
            json={'username': username, 'password': password},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                return data.get('user')
        return None
    except Exception as e:
        logger.error(f"Error verifying password via Data Layer: {e}")
        # Fallback to local verification for development
        return verify_password_local(username, password)


def verify_password_local(username: str, password: str) -> dict:
    """
    Local fallback authentication for development when Data Layer is unavailable.
    Uses hardcoded credentials - ONLY for development.
    """
    import hashlib

    # Development-only fallback credentials
    DEV_USERS = {
        'admin': {
            'password': 'ForgeForth@API2026!',
            'role': 'admin',
            'name': 'API Administrator',
        },
        'developer': {
            'password': 'DevAccess2026!',
            'role': 'developer',
            'name': 'Developer',
        },
    }

    user_data = DEV_USERS.get(username.lower())
    if user_data and user_data['password'] == password:
        logger.warning("Using local fallback authentication - Data Layer unavailable")
        return {
            'id': 'local-' + username,
            'username': username,
            'email': f'{username}@forgeforthafrica.com',
            'role': user_data['role'],
            'name': user_data['name'],
        }
    return None


def is_authenticated(request) -> bool:
    """Check if the current request is authenticated."""
    return request.session.get('api_service_authenticated', False)


def get_current_user(request) -> dict:
    """Get the current authenticated user."""
    if not is_authenticated(request):
        return None
    return {
        'id': request.session.get('api_service_user_id'),
        'username': request.session.get('api_service_username'),
        'role': request.session.get('api_service_role'),
        'name': request.session.get('api_service_name'),
    }


def login_user(request, user_data: dict):
    """Log in a user by setting session variables."""
    if user_data:
        request.session['api_service_authenticated'] = True
        request.session['api_service_user_id'] = user_data.get('id', '')
        request.session['api_service_username'] = user_data.get('username', '')
        request.session['api_service_role'] = user_data.get('role', 'viewer')
        request.session['api_service_name'] = user_data.get('name', '')
        request.session['api_service_csrf'] = secrets.token_urlsafe(32)
        return True
    return False


def logout_user(request):
    """Log out the current user."""
    keys_to_remove = [
        'api_service_authenticated',
        'api_service_user_id',
        'api_service_username',
        'api_service_role',
        'api_service_name',
        'api_service_csrf',
    ]
    for key in keys_to_remove:
        request.session.pop(key, None)


def require_auth(view_func):
    """Decorator to require authentication for a view."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not is_authenticated(request):
            # Store the original URL for redirect after login
            request.session['api_service_next'] = request.get_full_path()
            return redirect('api-login')
        return view_func(request, *args, **kwargs)
    return wrapper


def require_role(allowed_roles):
    """Decorator to require specific roles."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not is_authenticated(request):
                request.session['api_service_next'] = request.get_full_path()
                return redirect('api-login')

            user_role = request.session.get('api_service_role')
            if user_role not in allowed_roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('docs')

            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
