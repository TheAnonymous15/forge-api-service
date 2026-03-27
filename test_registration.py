#!/usr/bin/env python
"""
Test Registration Flow with Request Signing
"""
import os
import sys

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

import json
import time
import hmac
import hashlib
import base64
import secrets
import requests

def sign_request(method, path, body, client_id, secret_key):
    """Sign a request manually."""
    timestamp = str(int(time.time()))
    nonce = secrets.token_hex(16)
    body_hash = hashlib.sha256(body if body else b'').hexdigest()
    canonical = f"{timestamp}\n{method.upper()}\n{path}\n{body_hash}\n{nonce}"
    signature = hmac.new(
        secret_key.encode('utf-8'),
        canonical.encode('utf-8'),
        hashlib.sha256
    ).digest()
    signature_b64 = base64.b64encode(signature).decode('utf-8')
    return {
        'X-Signature': signature_b64,
        'X-Timestamp': timestamp,
        'X-Client-ID': client_id,
        'X-Nonce': nonce,
    }


def test_registration():
    """Test the full registration flow."""
    print("=" * 60)
    print("  REGISTRATION FLOW TEST")
    print("=" * 60)

    # Get secret from settings
    from django.conf import settings
    client_secret = settings.REGISTERED_API_CLIENTS['website']['secret_key']
    print(f"\nUsing client: website")
    print(f"Secret: {client_secret[:10]}...")

    # Registration data
    data = {
        'email': 'daniel.kinyua@tutamail.com',
        'password': 'SecurePass123!',
        'confirm_password': 'SecurePass123!',
        'first_name': 'Daniel',
        'last_name': 'Kinyua',
        'phone': '+254724562524',
        'country': 'Kenya',
        'role': 'talent',
    }

    path = '/api/v1/auth/register/'
    url = 'http://localhost:8000' + path
    body = json.dumps(data).encode('utf-8')

    # Sign the request
    headers = sign_request('POST', path, body, 'website', client_secret)
    headers['Content-Type'] = 'application/json'

    print(f"\nRequest URL: {url}")
    print(f"Request Data: {json.dumps(data, indent=2)}")
    print(f"\nSigning Headers:")
    for k, v in headers.items():
        if k.startswith('X-'):
            print(f"  {k}: {v[:40]}..." if len(v) > 40 else f"  {k}: {v}")

    print("\nSending request...")

    try:
        response = requests.post(url, data=body, headers=headers, timeout=30)

        print(f"\nResponse Status: {response.status_code}")

        # Check response signature
        if response.headers.get('X-Response-Signature'):
            print("\nResponse is SIGNED by server:")
            print(f"  X-Response-Signature: {response.headers.get('X-Response-Signature')[:40]}...")
            print(f"  X-Response-ID: {response.headers.get('X-Response-ID')}")

        print(f"\nResponse Body:")
        try:
            data = response.json()
            print(json.dumps(data, indent=2))
        except:
            print(response.text)

        if response.status_code in [200, 201]:
            print("\n" + "=" * 60)
            print("  SUCCESS! User registered.")
            print("  Check email for verification link.")
            print("=" * 60)
            return True
        else:
            print("\n" + "=" * 60)
            print("  FAILED - See error above")
            print("=" * 60)
            return False

    except requests.exceptions.ConnectionError:
        print("\nERROR: Could not connect to API service")
        print("Make sure the server is running: python manage.py runserver 8000")
        return False
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_registration()
    sys.exit(0 if success else 1)

