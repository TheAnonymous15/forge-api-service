# -*- coding: utf-8 -*-
"""Data Layer Client - Signed Communication"""
import hmac, hashlib, json, time, base64, secrets, logging, requests
from typing import Dict, Any
from django.conf import settings
logger = logging.getLogger("api_service")
def get_config():
    return (
        getattr(settings, "DATA_LAYER_URL", "http://localhost:9005"),
        getattr(settings, "API_DATA_LAYER_SECRET", "ff_api_data_layer_secret_2026_secure")
    )
def sign_request(method, path, body=b""):
    url, secret = get_config()
    ts = str(int(time.time()))
    nonce = secrets.token_hex(16)
    body_hash = hashlib.sha256(body or b"").hexdigest()
    canonical = f"{ts}\n{method.upper()}\n{path}\n{body_hash}\n{nonce}"
    sig = base64.b64encode(hmac.new(secret.encode(), canonical.encode(), hashlib.sha256).digest()).decode()
    return {"X-Signature": sig, "X-Timestamp": ts, "X-Nonce": nonce, "X-Client-ID": "api-service", "Content-Type": "application/json"}
def post(endpoint, data):
    url, _ = get_config()
    body = json.dumps(data).encode()
    headers = sign_request("POST", endpoint, body)
    return requests.post(f"{url}{endpoint}", headers=headers, data=body, timeout=30).json()
def get_dl(endpoint, params=None):
    url, _ = get_config()
    headers = sign_request("GET", endpoint)
    return requests.get(f"{url}{endpoint}", headers=headers, params=params, timeout=30).json()
def sign_response(data):
    ts, rid = str(int(time.time())), secrets.token_hex(16)
    body = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    canonical = f"{ts}\n{hashlib.sha256(body).hexdigest()}\n{rid}"
    secret = getattr(settings, "FRONTEND_API_SECRET", "ff_frontend_secret_2026")
    sig = base64.b64encode(hmac.new(secret.encode(), canonical.encode(), hashlib.sha256).digest()).decode()
    return {**data, "_signature": {"sig": sig, "ts": ts, "id": rid}}
