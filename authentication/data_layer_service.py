# -*- coding: utf-8 -*-
"""
Authentication Data Layer Service
=================================
Service layer that delegates all authentication data operations to the data layer.
The API service is STATELESS - no direct database access.
"""
import logging
import secrets
import hmac
import hashlib
import base64
from datetime import timedelta
from typing import Dict, Optional, Tuple, Any

from django.conf import settings
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string

from core.data_layer_client import get_data_layer_client, DataLayerException

logger = logging.getLogger('api_service.auth')


class AuthDataLayerService:
    """
    Service for authentication operations via data layer.

    This service acts as an intermediary between the API views
    and the data layer, handling all authentication-related data operations.
    """

    def __init__(self):
        self.client = get_data_layer_client()

    # =====================
    # User Registration
    # =====================

    def register_user(self, user_data: Dict, request=None) -> Tuple[Dict, int]:
        """
        Register a new user via the data layer.

        Args:
            user_data: User registration data
            request: HTTP request for IP tracking

        Returns:
            Tuple of (response_data, status_code)
        """
        # Add registration metadata
        if request:
            user_data['registration_ip'] = self._get_client_ip(request)
            user_data['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]

        user_data['registered_at'] = timezone.now().isoformat()

        # Call data layer
        response, status_code = self.client.create_user(user_data)

        if status_code == 201 and response.get('success'):
            user = response.get('user', {})
            verification_token = response.get('verification_token')

            # Send verification email if enabled
            if settings.ENABLE_EMAIL_VERIFICATION and verification_token:
                self._send_verification_email(user, verification_token)

            return {
                'success': True,
                'message': 'Registration successful. Please check your email to verify your account.',
                'data': {
                    'user': user,
                    'requires_verification': settings.ENABLE_EMAIL_VERIFICATION,
                }
            }, 201

        return response, status_code

    # =====================
    # User Login
    # =====================

    def login_user(self, credentials: Dict, request=None) -> Tuple[Dict, int]:
        """
        Authenticate user via data layer.

        Args:
            credentials: Login credentials (email, password)
            request: HTTP request for logging

        Returns:
            Tuple of (response_data, status_code)
        """
        # Add request metadata
        if request:
            credentials['ip_address'] = self._get_client_ip(request)
            credentials['user_agent'] = request.META.get('HTTP_USER_AGENT', '')[:500]
            credentials['device_info'] = {
                'ip': credentials['ip_address'],
                'user_agent': credentials['user_agent'],
            }

        # Call data layer login endpoint
        response, status_code = self.client.login_user(credentials)

        if status_code == 200 and response.get('success'):
            return {
                'success': True,
                'message': 'Login successful',
                'data': {
                    'user': response.get('user'),
                    'tokens': response.get('tokens'),
                    'requires_2fa': response.get('requires_2fa', False),
                }
            }, 200

        # Handle specific error cases
        if response.get('requires_verification'):
            return {
                'success': False,
                'error': {
                    'code': 'EMAIL_NOT_VERIFIED',
                    'message': 'Please verify your email address before logging in.',
                }
            }, 403

        if response.get('requires_2fa'):
            return {
                'success': True,
                'requires_2fa': True,
                'message': 'Two-factor authentication required',
                'data': {
                    'session_token': response.get('session_token'),
                }
            }, 200

        return {
            'success': False,
            'error': {
                'code': 'INVALID_CREDENTIALS',
                'message': response.get('error', 'Invalid email or password'),
            }
        }, status_code

    # =====================
    # Email Verification
    # =====================

    def verify_email(self, token: str, user_id: str, timestamp: str, signature: str) -> Tuple[Dict, int]:
        """
        Verify user email address.

        Args:
            token: Verification token
            user_id: User ID
            timestamp: Token timestamp
            signature: Request signature

        Returns:
            Tuple of (response_data, status_code)
        """
        # Verify the signature first (done locally for security)
        if not self._verify_email_signature(token, user_id, timestamp, signature):
            return {
                'success': False,
                'error': {
                    'code': 'INVALID_SIGNATURE',
                    'message': 'Invalid verification link. Please check your email for the correct link.',
                }
            }, 400

        # Check if token is expired (24 hours)
        try:
            token_time = int(timestamp)
            if timezone.now().timestamp() > token_time:
                return {
                    'success': False,
                    'error': {
                        'code': 'TOKEN_EXPIRED',
                        'message': 'Verification link has expired. Please request a new one.',
                    }
                }, 400
        except (ValueError, TypeError):
            return {
                'success': False,
                'error': {
                    'code': 'INVALID_TOKEN',
                    'message': 'Invalid verification token.',
                }
            }, 400

        # Call data layer to verify
        response, status_code = self.client.verify_email(token, user_id)

        if status_code == 200 and response.get('success'):
            return {
                'success': True,
                'message': 'Email verified successfully. You can now log in.',
            }, 200

        return response, status_code

    # =====================
    # Password Reset
    # =====================

    def request_password_reset(self, email: str) -> Tuple[Dict, int]:
        """
        Request password reset for user.

        Args:
            email: User email address

        Returns:
            Tuple of (response_data, status_code)
        """
        response, status_code = self.client.request_password_reset(email)

        if status_code == 200 and response.get('success'):
            # Send password reset email
            user = response.get('user', {})
            reset_token = response.get('reset_token')

            if reset_token:
                self._send_password_reset_email(user, reset_token)

            return {
                'success': True,
                'message': 'If an account exists with this email, you will receive a password reset link.',
            }, 200

        # Always return success message to prevent email enumeration
        return {
            'success': True,
            'message': 'If an account exists with this email, you will receive a password reset link.',
        }, 200

    def reset_password(self, token: str, new_password: str) -> Tuple[Dict, int]:
        """
        Reset user password with token.

        Args:
            token: Password reset token
            new_password: New password

        Returns:
            Tuple of (response_data, status_code)
        """
        response, status_code = self.client.reset_password(token, new_password)

        if status_code == 200 and response.get('success'):
            return {
                'success': True,
                'message': 'Password reset successfully. You can now log in with your new password.',
            }, 200

        return response, status_code

    def change_password(self, user_id: str, old_password: str, new_password: str) -> Tuple[Dict, int]:
        """
        Change user password.

        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password

        Returns:
            Tuple of (response_data, status_code)
        """
        response, status_code = self.client.change_password(user_id, old_password, new_password)

        if status_code == 200 and response.get('success'):
            return {
                'success': True,
                'message': 'Password changed successfully.',
            }, 200

        return response, status_code

    # =====================
    # User Management
    # =====================

    def get_user(self, user_id: str) -> Tuple[Dict, int]:
        """Get user by ID."""
        return self.client.get_user(user_id)

    def get_user_by_email(self, email: str) -> Tuple[Dict, int]:
        """Get user by email."""
        return self.client.get_user_by_email(email)

    def update_user(self, user_id: str, data: Dict) -> Tuple[Dict, int]:
        """Update user data."""
        return self.client.update_user(user_id, data)

    def check_email_exists(self, email: str) -> bool:
        """Check if email is already registered."""
        response, status_code = self.client.check_email_exists(email)
        return response.get('exists', False) if status_code == 200 else False

    def check_phone_exists(self, phone: str) -> bool:
        """Check if phone is already registered."""
        response, status_code = self.client.check_phone_exists(phone)
        return response.get('exists', False) if status_code == 200 else False

    # =====================
    # Resend Verification
    # =====================

    def resend_verification_email(self, email: str) -> Tuple[Dict, int]:
        """
        Resend verification email.

        Args:
            email: User email address

        Returns:
            Tuple of (response_data, status_code)
        """
        # Get user from data layer
        response, status_code = self.client.get_user_by_email(email)

        if status_code != 200 or not response.get('results'):
            return {
                'success': True,
                'message': 'If an account exists with this email, a verification link will be sent.',
            }, 200

        user = response.get('results', [{}])[0]

        if user.get('is_verified'):
            return {
                'success': False,
                'error': {
                    'code': 'ALREADY_VERIFIED',
                    'message': 'This email is already verified.',
                }
            }, 400

        # Create new verification token
        token_response, token_status = self.client.create_verification_token(user.get('id'))

        if token_status == 201 and token_response.get('success'):
            verification_token = token_response.get('token')
            self._send_verification_email(user, verification_token)

        return {
            'success': True,
            'message': 'If an account exists with this email, a verification link will be sent.',
        }, 200

    # =====================
    # Helper Methods
    # =====================

    def _get_client_ip(self, request) -> str:
        """Get client IP from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')

    def _verify_email_signature(self, token: str, user_id: str, timestamp: str, signature: str) -> bool:
        """Verify email verification signature."""
        try:
            signing_key = getattr(settings, 'API_SIGNING_SECRET', settings.SECRET_KEY)
            signature_data = f"{token}:{user_id}:{timestamp}"

            expected_signature = hmac.new(
                signing_key.encode('utf-8'),
                signature_data.encode('utf-8'),
                hashlib.sha256
            ).digest()
            expected_b64 = base64.urlsafe_b64encode(expected_signature).decode('utf-8').rstrip('=')

            return hmac.compare_digest(expected_b64, signature)
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return False

    def _send_verification_email(self, user: Dict, token: str) -> bool:
        """Send verification email to user."""
        try:
            # Create signature for the verification URL
            signing_key = getattr(settings, 'API_SIGNING_SECRET', settings.SECRET_KEY)
            expires_at = timezone.now() + timedelta(hours=24)
            timestamp = str(int(expires_at.timestamp()))

            signature_data = f"{token}:{user.get('id')}:{timestamp}"
            signature = hmac.new(
                signing_key.encode('utf-8'),
                signature_data.encode('utf-8'),
                hashlib.sha256
            ).digest()
            signature_b64 = base64.urlsafe_b64encode(signature).decode('utf-8').rstrip('=')

            # Build verification URL
            verification_url = (
                f"{settings.WEBSITE_URL}/verify-email"
                f"?token={token}"
                f"&uid={user.get('id')}"
                f"&ts={timestamp}"
                f"&sig={signature_b64}"
            )

            # Render email template
            context = {
                'first_name': user.get('first_name', 'User'),
                'verification_url': verification_url,
                'site_url': settings.WEBSITE_URL,
                'current_year': timezone.now().year,
            }

            html_message = render_to_string('email/verification.html', context)
            plain_message = f"""
Hello {user.get('first_name', 'User')},

Welcome to ForgeForth Africa! Please verify your email by clicking the link below:

{verification_url}

This link expires in 24 hours.

If you didn't create an account, please ignore this email.

Best regards,
ForgeForth Africa Team
            """

            send_mail(
                subject='Verify Your Email - ForgeForth Africa',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.get('email')],
                html_message=html_message,
                fail_silently=False,
            )

            logger.info(f"Verification email sent to {user.get('email')}")
            return True

        except Exception as e:
            logger.error(f"Failed to send verification email: {e}")
            return False

    def _send_password_reset_email(self, user: Dict, token: str) -> bool:
        """Send password reset email to user."""
        try:
            # Build reset URL
            reset_url = f"{settings.WEBSITE_URL}/reset-password?token={token}"

            context = {
                'first_name': user.get('first_name', 'User'),
                'reset_url': reset_url,
                'site_url': settings.WEBSITE_URL,
                'current_year': timezone.now().year,
            }

            html_message = render_to_string('email/password_reset.html', context)
            plain_message = f"""
Hello {user.get('first_name', 'User')},

We received a request to reset your password. Click the link below to reset it:

{reset_url}

This link expires in 1 hour.

If you didn't request a password reset, please ignore this email.

Best regards,
ForgeForth Africa Team
            """

            send_mail(
                subject='Reset Your Password - ForgeForth Africa',
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.get('email')],
                html_message=html_message,
                fail_silently=False,
            )

            logger.info(f"Password reset email sent to {user.get('email')}")
            return True

        except Exception as e:
            logger.error(f"Failed to send password reset email: {e}")
            return False


# Singleton instance
_auth_service: Optional[AuthDataLayerService] = None


def get_auth_service() -> AuthDataLayerService:
    """Get the auth data layer service singleton."""
    global _auth_service
    if _auth_service is None:
        _auth_service = AuthDataLayerService()
    return _auth_service

