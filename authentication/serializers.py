# -*- coding: utf-8 -*-
"""
Authentication Serializers - Stateless
======================================
Serializers for API request/response validation.
No model dependencies - API Service is stateless.
"""
import re
from rest_framework import serializers


class UserRegistrationSerializer(serializers.Serializer):
    """Serializer for user registration requests."""

    # Core authentication fields
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        required=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    # Profile fields
    first_name = serializers.CharField(max_length=100, required=True)
    last_name = serializers.CharField(max_length=100, required=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    phone_code = serializers.CharField(max_length=10, required=False, allow_blank=True)
    country = serializers.CharField(max_length=100, required=False, allow_blank=True)

    # Extended profile fields
    date_of_birth = serializers.DateField(required=False, allow_null=True)
    gender = serializers.ChoiceField(
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('non_binary', 'Non-binary'),
            ('prefer_not_to_say', 'Prefer not to say'),
        ],
        required=False,
        allow_blank=True
    )
    education_level = serializers.ChoiceField(
        choices=[
            ('high_school', 'High School'),
            ('certificate', 'Certificate'),
            ('diploma', 'Diploma'),
            ('bachelors', 'Bachelors'),
            ('masters', 'Masters'),
            ('doctorate', 'Doctorate'),
            ('other', 'Other'),
        ],
        required=False,
        allow_blank=True
    )
    opportunity_type = serializers.CharField(required=False, allow_blank=True)
    hear_about_us = serializers.CharField(max_length=100, required=False, allow_blank=True)
    bio = serializers.CharField(required=False, allow_blank=True)
    skills = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    preferred_fields = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )

    # Consent
    terms_accepted = serializers.BooleanField(required=True)

    def validate(self, attrs):
        if attrs.get('password') != attrs.get('confirm_password'):
            raise serializers.ValidationError({'confirm_password': 'Passwords do not match'})
        if not attrs.get('terms_accepted'):
            raise serializers.ValidationError({'terms_accepted': 'You must accept the terms and conditions'})
        return attrs


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login requests."""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    remember_me = serializers.BooleanField(default=False)


class UserSerializer(serializers.Serializer):
    """Serializer for user data responses."""
    id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)
    phone = serializers.CharField(read_only=True)
    country = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    date_joined = serializers.DateTimeField(read_only=True)
    last_login = serializers.DateTimeField(read_only=True)
    avatar_url = serializers.URLField(read_only=True, allow_null=True)
    metadata = serializers.JSONField(read_only=True)


class UserUpdateSerializer(serializers.Serializer):
    """Serializer for updating user data."""
    first_name = serializers.CharField(max_length=100, required=False)
    last_name = serializers.CharField(max_length=100, required=False)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    country = serializers.CharField(max_length=100, required=False, allow_blank=True)
    avatar_url = serializers.URLField(required=False, allow_blank=True)
    metadata = serializers.JSONField(required=False)


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change requests."""
    current_password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    confirm_new_password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        if attrs.get('new_password') != attrs.get('confirm_new_password'):
            raise serializers.ValidationError({'confirm_new_password': 'Passwords do not match'})
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request."""
    email = serializers.EmailField(required=True)


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation."""
    token = serializers.CharField(required=True)
    uid = serializers.UUIDField(required=True)
    new_password = serializers.CharField(
        required=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    confirm_new_password = serializers.CharField(
        required=True,
        style={'input_type': 'password'}
    )

    def validate(self, attrs):
        if attrs.get('new_password') != attrs.get('confirm_new_password'):
            raise serializers.ValidationError({'confirm_new_password': 'Passwords do not match'})
        return attrs


class EmailVerificationSerializer(serializers.Serializer):
    """Serializer for email verification."""
    token = serializers.CharField(required=True)
    uid = serializers.UUIDField(required=True)
    ts = serializers.CharField(required=True)
    sig = serializers.CharField(required=True)


class ResendVerificationSerializer(serializers.Serializer):
    """Serializer for resending verification email."""
    email = serializers.EmailField(required=True)


class TokenRefreshSerializer(serializers.Serializer):
    """Serializer for token refresh."""
    refresh = serializers.CharField(required=True)


class TokenVerifySerializer(serializers.Serializer):
    """Serializer for token verification."""
    token = serializers.CharField(required=True)


class TwoFactorSetupSerializer(serializers.Serializer):
    """Serializer for 2FA setup response."""
    secret = serializers.CharField(read_only=True)
    qr_code = serializers.CharField(read_only=True)
    provisioning_uri = serializers.CharField(read_only=True)


class TwoFactorEnableSerializer(serializers.Serializer):
    """Serializer for enabling 2FA."""
    code = serializers.CharField(required=True, min_length=6, max_length=6)


class TwoFactorVerifySerializer(serializers.Serializer):
    """Serializer for verifying 2FA code during login."""
    temp_token = serializers.CharField(required=True)
    code = serializers.CharField(required=True, min_length=6, max_length=6)


class TwoFactorDisableSerializer(serializers.Serializer):
    """Serializer for disabling 2FA."""
    password = serializers.CharField(required=True, style={'input_type': 'password'})
    code = serializers.CharField(required=True, min_length=6, max_length=6)


class BackupCodeSerializer(serializers.Serializer):
    """Serializer for backup code."""
    code = serializers.CharField(read_only=True)


class BackupCodeVerifySerializer(serializers.Serializer):
    """Serializer for verifying backup code."""
    temp_token = serializers.CharField(required=True)
    code = serializers.CharField(required=True, min_length=9, max_length=9)  # Format: XXXX-XXXX

