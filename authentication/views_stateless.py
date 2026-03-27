# -*- coding: utf-8 -*-
"""
Authentication Views - Stateless via Data Layer
===============================================
All authentication views delegate data operations to the data layer service.
The API service does NOT have direct database access.
"""
import logging

from django.conf import settings

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiParameter

from .data_layer_service import get_auth_service
from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    PasswordChangeSerializer,
    ResendVerificationSerializer,
)

logger = logging.getLogger('api_service.auth')


class RegisterView(APIView):
    """User registration endpoint - delegates to data layer."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=UserRegistrationSerializer,
        responses={
            201: OpenApiResponse(description='User created successfully'),
            400: OpenApiResponse(description='Validation error'),
        },
        tags=['auth']
    )
    def post(self, request):
        """Register a new user."""
        serializer = UserRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid registration data',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        # Delegate to data layer service
        auth_service = get_auth_service()
        response_data, status_code = auth_service.register_user(
            serializer.validated_data,
            request=request
        )

        return Response(response_data, status=status_code)


class LoginView(APIView):
    """User login endpoint - delegates to data layer."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=UserLoginSerializer,
        responses={
            200: OpenApiResponse(description='Login successful'),
            400: OpenApiResponse(description='Invalid credentials'),
            403: OpenApiResponse(description='Email not verified or 2FA required'),
        },
        tags=['auth']
    )
    def post(self, request):
        """Authenticate user and return tokens."""
        serializer = UserLoginSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid login data',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        # Delegate to data layer service
        auth_service = get_auth_service()
        response_data, status_code = auth_service.login_user(
            serializer.validated_data,
            request=request
        )

        return Response(response_data, status=status_code)


class LogoutView(APIView):
    """User logout endpoint."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={200: OpenApiResponse(description='Logout successful')},
        tags=['auth']
    )
    def post(self, request):
        """Logout user."""
        return Response({
            'success': True,
            'message': 'Logged out successfully'
        }, status=status.HTTP_200_OK)


class VerifyEmailView(APIView):
    """Email verification endpoint - delegates to data layer."""

    permission_classes = [AllowAny]

    @extend_schema(
        parameters=[
            OpenApiParameter(name='token', type=str, required=True),
            OpenApiParameter(name='uid', type=str, required=True),
            OpenApiParameter(name='ts', type=str, required=True),
            OpenApiParameter(name='sig', type=str, required=True),
        ],
        responses={
            200: OpenApiResponse(description='Email verified successfully'),
            400: OpenApiResponse(description='Invalid or expired token'),
        },
        tags=['auth']
    )
    def get(self, request):
        """Verify email with signed token."""
        token = request.query_params.get('token')
        user_id = request.query_params.get('uid')
        timestamp = request.query_params.get('ts')
        signature = request.query_params.get('sig')

        if not all([token, user_id, timestamp, signature]):
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_PARAMS',
                    'message': 'Missing verification parameters',
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.verify_email(
            token, user_id, timestamp, signature
        )

        return Response(response_data, status=status_code)

    def post(self, request):
        """Verify email with token in body."""
        token = request.data.get('token')
        user_id = request.data.get('uid') or request.data.get('user_id')
        timestamp = request.data.get('ts') or request.data.get('timestamp')
        signature = request.data.get('sig') or request.data.get('signature')

        if not all([token, user_id, timestamp, signature]):
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_PARAMS',
                    'message': 'Missing verification parameters',
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.verify_email(
            token, user_id, timestamp, signature
        )

        return Response(response_data, status=status_code)


class ResendVerificationView(APIView):
    """Resend verification email endpoint."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=ResendVerificationSerializer,
        responses={
            200: OpenApiResponse(description='Verification email sent'),
            400: OpenApiResponse(description='Invalid request'),
        },
        tags=['auth']
    )
    def post(self, request):
        """Resend verification email."""
        serializer = ResendVerificationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid email',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.resend_verification_email(
            serializer.validated_data['email']
        )

        return Response(response_data, status=status_code)


class PasswordResetRequestView(APIView):
    """Request password reset endpoint."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=PasswordResetRequestSerializer,
        responses={200: OpenApiResponse(description='Password reset email sent')},
        tags=['auth']
    )
    def post(self, request):
        """Request password reset link."""
        serializer = PasswordResetRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid email',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.request_password_reset(
            serializer.validated_data['email']
        )

        return Response(response_data, status=status_code)


class PasswordResetConfirmView(APIView):
    """Confirm password reset endpoint."""

    permission_classes = [AllowAny]

    @extend_schema(
        request=PasswordResetConfirmSerializer,
        responses={
            200: OpenApiResponse(description='Password reset successfully'),
            400: OpenApiResponse(description='Invalid or expired token'),
        },
        tags=['auth']
    )
    def post(self, request):
        """Reset password with token."""
        serializer = PasswordResetConfirmSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid data',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.reset_password(
            serializer.validated_data['token'],
            serializer.validated_data['new_password']
        )

        return Response(response_data, status=status_code)


class PasswordChangeView(APIView):
    """Change password endpoint for authenticated users."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        request=PasswordChangeSerializer,
        responses={
            200: OpenApiResponse(description='Password changed successfully'),
            400: OpenApiResponse(description='Invalid current password'),
        },
        tags=['auth']
    )
    def post(self, request):
        """Change user password."""
        serializer = PasswordChangeSerializer(data=request.data)

        if not serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'code': 'VALIDATION_ERROR',
                    'message': 'Invalid data',
                    'details': serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        response_data, status_code = auth_service.change_password(
            str(request.user.id),
            serializer.validated_data['old_password'],
            serializer.validated_data['new_password']
        )

        return Response(response_data, status=status_code)


class CheckEmailView(APIView):
    """Check if email exists endpoint."""

    permission_classes = [AllowAny]

    @extend_schema(
        responses={200: OpenApiResponse(description='Email check result')},
        tags=['auth']
    )
    def post(self, request):
        """Check if email is already registered."""
        email = request.data.get('email', '').lower().strip()

        if not email:
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_EMAIL',
                    'message': 'Email is required',
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        exists = auth_service.check_email_exists(email)

        return Response({
            'success': True,
            'exists': exists,
        }, status=status.HTTP_200_OK)


class CheckPhoneView(APIView):
    """Check if phone exists endpoint."""

    permission_classes = [AllowAny]

    @extend_schema(
        responses={200: OpenApiResponse(description='Phone check result')},
        tags=['auth']
    )
    def post(self, request):
        """Check if phone number is already registered."""
        phone = request.data.get('phone_number', '').strip()

        if not phone:
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_PHONE',
                    'message': 'Phone number is required',
                }
            }, status=status.HTTP_400_BAD_REQUEST)

        auth_service = get_auth_service()
        exists = auth_service.check_phone_exists(phone)

        return Response({
            'success': True,
            'exists': exists,
        }, status=status.HTTP_200_OK)


class MeView(APIView):
    """Get current user profile endpoint."""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        responses={200: OpenApiResponse(description='Current user data')},
        tags=['auth']
    )
    def get(self, request):
        """Get current authenticated user's data."""
        auth_service = get_auth_service()
        response_data, status_code = auth_service.get_user(str(request.user.id))

        if status_code == 200:
            return Response({
                'success': True,
                'data': response_data,
            }, status=status.HTTP_200_OK)

        return Response(response_data, status=status_code)

