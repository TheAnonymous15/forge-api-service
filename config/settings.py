# -*- coding: utf-8 -*-
"""
ForgeForth Africa API Service - Django Settings
===============================================
"""
import os
from pathlib import Path
from datetime import timedelta

import dj_database_url
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent

# =============================================================================
# Core Settings
# =============================================================================

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-change-me-in-production')
DEBUG = os.getenv('DEBUG', 'True').lower() in ('true', '1', 'yes')
DJANGO_ENV = os.getenv('DJANGO_ENV', 'development')
IS_PRODUCTION = DJANGO_ENV == 'production'

ALLOWED_HOSTS = [
    h.strip() for h in
    os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1,0.0.0.0,api.forgeforthafrica.com').split(',')
]

# =============================================================================
# API Request/Response Signing
# =============================================================================
# ALL API requests must be signed - including register, login, etc.
# This ensures requests come from authorized services (website, portals) only
ENABLE_REQUEST_SIGNING = True
REQUIRE_REQUEST_SIGNING = IS_PRODUCTION  # Required in production, optional in dev for testing
SIGNING_KEY = os.getenv('API_SIGNING_KEY')

# =============================================================================
# Application Definition
# =============================================================================

DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    'django_celery_beat',
    'django_celery_results',
]

LOCAL_APPS = [
    'core',
    'authentication',
    'users',
    'data_layer',
     'api_service',
    # Subsystem Apps
    'profiles',
    'organizations',
    'applications',
    'communications',
    'intelligence',
    'matching',
    'media',
    'analytics',
    'administration',
    'security',
    'storage',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# =============================================================================
# Middleware
# =============================================================================

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # API signing and IP validation
    'core.middleware.SignatureVerificationMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',
            BASE_DIR / 'core' / 'templates',
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# =============================================================================
# Database
# =============================================================================

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///db.sqlite3')
TEST_DATABASE_URL = os.getenv('TEST_DATABASE_URL', 'sqlite:///test_db.sqlite3')

DATABASES = {
    'default': dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=600,
        conn_health_checks=True,
    ),
    # Test database for API documentation testing
    'test_api': dj_database_url.parse(
        TEST_DATABASE_URL,
        conn_max_age=600,
        conn_health_checks=True,
    )
}

# Database Router for test mode
DATABASE_ROUTERS = ['core.test_db_middleware.TestDatabaseRouter']

# =============================================================================
# Custom User Model
# =============================================================================

# API Service is stateless - uses Django's default User model for session management
# Actual user data is stored in Data Layer
AUTH_USER_MODEL = 'auth.User'

# =============================================================================
# Password Validation
# =============================================================================

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', 'OPTIONS': {'min_length': 8}},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
]

# =============================================================================
# Internationalization
# =============================================================================

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Johannesburg'
USE_I18N = True
USE_TZ = True

# =============================================================================
# Static & Media Files
# =============================================================================

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'mediafiles'

# =============================================================================
# REST Framework
# =============================================================================

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': os.getenv('RATE_LIMIT_ANONYMOUS', '100/hour'),
        'user': os.getenv('RATE_LIMIT_AUTHENTICATED', '1000/hour'),
    },
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'EXCEPTION_HANDLER': 'core.exceptions.custom_exception_handler',
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
}

if DEBUG:
    REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'].append(
        'rest_framework.renderers.BrowsableAPIRenderer'
    )

# =============================================================================
# JWT Settings
# =============================================================================

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.getenv('JWT_ACCESS_TOKEN_MINUTES', 30))),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.getenv('JWT_REFRESH_TOKEN_DAYS', 7))),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': os.getenv('JWT_SECRET_KEY', SECRET_KEY),
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'USER_AUTHENTICATION_RULE': 'rest_framework_simplejwt.authentication.default_user_authentication_rule',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'TOKEN_USER_CLASS': 'rest_framework_simplejwt.models.TokenUser',
}

# =============================================================================
# CORS Settings
# =============================================================================

CORS_ALLOWED_ORIGINS = [
    origin.strip() for origin in
    os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://localhost:8000,http://localhost:9880,http://127.0.0.1:8000,http://127.0.0.1:9880').split(',')
]
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = DEBUG
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
    'x-client-id',
    'x-timestamp',
    'x-nonce',
    'x-signature',
    'x-test-mode',
]

# =============================================================================
# CSRF Settings
# =============================================================================

CSRF_TRUSTED_ORIGINS = [
    origin.strip() for origin in
    os.getenv('CSRF_TRUSTED_ORIGINS', 'http://localhost:8000,https://forgeforthafrica.com,https://api.forgeforthafrica.com').split(',')
]

# =============================================================================
# Cache (Redis)
# =============================================================================

REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# =============================================================================
# Celery Settings
# =============================================================================

CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/1')
CELERY_RESULT_BACKEND = 'django-db'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# =============================================================================
# Email Settings (Same as main website)
# =============================================================================

EMAIL_BACKEND = os.getenv('EMAIL_BACKEND')
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_PORT = int(os.getenv('EMAIL_PORT'))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL')
CONTACT_EMAIL = os.getenv('CONTACT_EMAIL')

# =============================================================================
# API Documentation (drf-spectacular)
# =============================================================================

SPECTACULAR_SETTINGS = {
    'TITLE': 'ForgeForth Africa API',
    'DESCRIPTION': 'Enterprise Talent Infrastructure Platform - Central API Service',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'CONTACT': {'email': 'api@forgeforthafrica.com'},
    'TAGS': [
        {'name': 'auth', 'description': 'Authentication & Identity'},
        {'name': 'users', 'description': 'User Management'},
        {'name': 'profiles', 'description': 'Talent Profiles'},
        {'name': '2fa', 'description': 'Two-Factor Authentication'},
    ],
    'SECURITY': [{'Bearer': []}],
    'COMPONENT_SPLIT_REQUEST': True,
}

# =============================================================================
# Security Settings (Production)
# =============================================================================

if IS_PRODUCTION:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# =============================================================================
# Logging
# =============================================================================

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'api_service.log',
            'maxBytes': 5 * 1024 * 1024,
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'api_service': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG' if DEBUG else 'INFO',
            'propagate': False,
        },
    },
}

# =============================================================================
# Platform URLs
# =============================================================================

WEBSITE_URL = os.getenv('WEBSITE_URL', 'http://localhost:9880')
TALENT_PORTAL_URL = os.getenv('TALENT_PORTAL_URL', 'http://localhost:9003')
EMPLOYER_PORTAL_URL = os.getenv('EMPLOYER_PORTAL_URL', 'http://localhost:9004')
ADMIN_PORTAL_URL = os.getenv('ADMIN_PORTAL_URL', 'http://localhost:9001')

# =============================================================================
# Feature Flags
# =============================================================================

ENABLE_2FA = os.getenv('ENABLE_2FA', 'True').lower() in ('true', '1', 'yes')
ENABLE_EMAIL_VERIFICATION = os.getenv('ENABLE_EMAIL_VERIFICATION', 'True').lower() in ('true', '1', 'yes')

# =============================================================================
# API Request/Response Signing
# =============================================================================

# Server-side signing secret for responses
API_SIGNING_SECRET = os.getenv('API_SIGNING_SECRET', SECRET_KEY)

# Enable/require request signing (both should be True in production)
ENABLE_REQUEST_SIGNING = os.getenv('ENABLE_REQUEST_SIGNING', 'True').lower() in ('true', '1', 'yes')
REQUIRE_REQUEST_SIGNING = os.getenv('REQUIRE_REQUEST_SIGNING', 'True').lower() in ('true', '1', 'yes')

# Hosting server IP - only this IP can access the API in production
HOSTING_SERVER_IP = os.getenv('HOSTING_SERVER_IP', '')

# Development IPs (always allowed in dev mode)
DEV_ALLOWED_IPS = ['127.0.0.1', 'localhost', '0.0.0.0']

# Per-client API credentials with IP whitelisting
# Each client (website, portal, etc.) has its own unique secret
REGISTERED_API_CLIENTS = {
    'website': {
        'name': 'ForgeForth Website',
        'secret_key': os.getenv('WEBSITE_CLIENT_SECRET', 'website-dev-secret'),
        'allowed_ips': [HOSTING_SERVER_IP] if IS_PRODUCTION else DEV_ALLOWED_IPS,
        'is_active': True,
    },
    'talent-portal': {
        'name': 'Talent Portal',
        'secret_key': os.getenv('TALENT_PORTAL_CLIENT_SECRET', 'talent-dev-secret'),
        'allowed_ips': [HOSTING_SERVER_IP] if IS_PRODUCTION else DEV_ALLOWED_IPS,
        'is_active': True,
    },
    'admin-portal': {
        'name': 'Admin Portal',
        'secret_key': os.getenv('ADMIN_PORTAL_CLIENT_SECRET', 'admin-dev-secret'),
        'allowed_ips': [HOSTING_SERVER_IP] if IS_PRODUCTION else DEV_ALLOWED_IPS,
        'is_active': True,
    },
    'org-portal': {
        'name': 'Organization Portal',
        'secret_key': os.getenv('ORG_PORTAL_CLIENT_SECRET', 'org-dev-secret'),
        'allowed_ips': [HOSTING_SERVER_IP] if IS_PRODUCTION else DEV_ALLOWED_IPS,
        'is_active': True,
    },
    'data-layer': {
        'name': 'Data Layer Service',
        'secret_key': os.getenv('DATA_LAYER_CLIENT_SECRET', 'data-layer-dev-secret'),
        'allowed_ips': [HOSTING_SERVER_IP] if IS_PRODUCTION else DEV_ALLOWED_IPS,
        'is_active': True,
    },
    'default': {
        'name': 'Default Client (Development)',
        'secret_key': API_SIGNING_SECRET,
        'allowed_ips': DEV_ALLOWED_IPS if DEBUG else [],
        'is_active': DEBUG,  # Only active in development
    },
}

# =============================================================================
# API Service ↔ Data Layer Signing (Shared Secret)
# =============================================================================
API_DATA_LAYER_SECRET = os.getenv('API_DATA_LAYER_SECRET', 'ff_api_data_layer_secret_2026_secure')

# =============================================================================
# Data Layer Service Configuration
# =============================================================================
# The API service is STATELESS - all data operations are delegated to the data layer

DATA_LAYER_URL = os.getenv('DATA_LAYER_URL', 'http://localhost:9005')
DATA_LAYER_API_KEY = os.getenv('DATA_LAYER_API_KEY', 'data-layer-api-key-dev')
DATA_LAYER_SIGNING_KEY = os.getenv('DATA_LAYER_SIGNING_KEY', 'data-layer-signing-key-dev')
DATA_LAYER_TIMEOUT = int(os.getenv('DATA_LAYER_TIMEOUT', '30'))

# Enable/disable data layer (when disabled, uses local database - for testing only)
USE_DATA_LAYER = os.getenv('USE_DATA_LAYER', 'True').lower() in ('true', '1', 'yes')

# =============================================================================
# Default Auto Field
# =============================================================================

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

