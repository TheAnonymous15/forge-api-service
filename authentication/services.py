# -*- coding: utf-8 -*-
"""
Authentication Services - API Service Layer
============================================
IMPORTANT: API Service is STATELESS.

All 2FA operations are delegated to the Data Layer service.
This file contains only utility functions that don't require database access.
"""
import secrets
import hashlib
import base64
import io
import logging

try:
    import pyotp
    import qrcode
    HAS_2FA_DEPS = True
except ImportError:
    HAS_2FA_DEPS = False

from django.conf import settings

logger = logging.getLogger('api_service.authentication')


class TwoFactorUtils:
    """
    Utility class for two-factor authentication operations.
    These are stateless helper functions - actual data operations go to Data Layer.
    """

    @staticmethod
    def generate_secret():
        """Generate a new TOTP secret."""
        if not HAS_2FA_DEPS:
            raise ImportError("pyotp is required for 2FA")
        return pyotp.random_base32()

    @staticmethod
    def get_totp(secret):
        """Get TOTP object for a secret."""
        if not HAS_2FA_DEPS:
            raise ImportError("pyotp is required for 2FA")
        return pyotp.TOTP(secret)

    @classmethod
    def generate_qr_code(cls, email, secret):
        """Generate QR code for authenticator app setup."""
        if not HAS_2FA_DEPS:
            raise ImportError("pyotp and qrcode are required for 2FA")

        totp = cls.get_totp(secret)
        provisioning_uri = totp.provisioning_uri(
            name=email,
            issuer_name='ForgeForth Africa'
        )

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)

        return base64.b64encode(buffer.getvalue()).decode('utf-8')

    @staticmethod
    def verify_totp(secret, code):
        """Verify a TOTP code."""
        if not HAS_2FA_DEPS:
            raise ImportError("pyotp is required for 2FA")
        totp = pyotp.TOTP(secret)
        return totp.verify(code, valid_window=1)

    @staticmethod
    def generate_backup_codes(count=10):
        """Generate backup codes."""
        codes = []
        for _ in range(count):
            code = secrets.token_hex(4).upper()
            code_formatted = f"{code[:4]}-{code[4:]}"
            code_hash = hashlib.sha256(code_formatted.encode()).hexdigest()
            codes.append({
                'code': code_formatted,
                'hash': code_hash
            })
        return codes

    @staticmethod
    def verify_backup_code(code, code_hash):
        """Verify a backup code against its hash."""
        return hashlib.sha256(code.encode()).hexdigest() == code_hash

