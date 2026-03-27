    # -*- coding: utf-8 -*-
"""
ForgeForth Africa API Service - URL Configuration
=================================================
Central API Service integrating all subsystems.
All endpoints require signed requests and return signed responses.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from core.views import (
    health_check, api_root, docs_view, health_ui,
    country_codes, api_login, api_logout,
    ajax_login, ajax_change_password, ajax_access_request,
    data_layer_ajax_login, data_layer_ajax_change_password, data_layer_ajax_access_request
)

urlpatterns = [
    # Authentication (Page-based)
    path('login/', api_login, name='api-login'),
    path('logout/', api_logout, name='api-logout'),

    # AJAX Authentication Endpoints - API Service (Frontend → API Service → Data Layer)
    path('api/v1/api-service/auth/login/', ajax_login, name='ajax-login'),
    path('api/v1/api-service/auth/change-password/', ajax_change_password, name='ajax-change-password'),
    path('api/v1/api-service/access-requests/', ajax_access_request, name='ajax-access-request'),

    # AJAX Authentication Endpoints - Data Layer (Frontend → API Service → Data Layer)
    path('api/v1/data-layer/auth/login/', data_layer_ajax_login, name='data-layer-ajax-login'),
    path('api/v1/data-layer/auth/change-password/', data_layer_ajax_change_password, name='data-layer-ajax-change-password'),
    path('api/v1/data-layer/access-requests/', data_layer_ajax_access_request, name='data-layer-ajax-access-request'),

    # Root & Health (with UI) - Protected
    path('', docs_view, name='api-root'),
    path('docs/', docs_view, name='docs'),
    path('health/', health_ui, name='health-check'),
    path('api/health/', health_check, name='api-health'),

    # Utility endpoints
    path('api/country-codes/', country_codes, name='country-codes'),

    # Admin
    path('admin/', admin.site.urls),

    # ==========================================================================
    # API v1 - All Subsystems
    # ==========================================================================
    # Authentication & Users
    path('api/v1/auth/', include('authentication.urls', namespace='auth')),
    path('api/v1/users/', include('users.urls', namespace='users')),

    # Profiles (Talent profiles, skills, education, experience)
    path('api/v1/profiles/', include('profiles.urls', namespace='profiles')),

    # Organizations (Companies, opportunities)
    path('api/v1/organizations/', include('organizations.urls', namespace='organizations')),

    # Applications (Job applications, interviews)
    path('api/v1/applications/', include('applications.urls', namespace='applications')),

    # Communications (Notifications, messages, emails)
    path('api/v1/communications/', include('communications.urls', namespace='communications')),

    # Intelligence (CV parsing, skill extraction)
    path('api/v1/intelligence/', include('intelligence.urls', namespace='intelligence')),

    # Matching (Talent-opportunity matching)
    path('api/v1/matching/', include('matching.urls', namespace='matching')),

    # Media (Files, documents, processing)
    path('api/v1/media/', include('media.urls', namespace='media')),

    # Analytics (Platform analytics, reporting)
    path('api/v1/analytics/', include('analytics.urls', namespace='analytics')),

    # Administration (Admin tools, moderation)
    path('api/v1/administration/', include('administration.urls', namespace='administration')),

    # Security (Audit logs, security events)
    path('api/v1/security/', include('security.urls', namespace='security')),

    # Storage (File storage service)
    path('api/v1/storage/', include('storage.urls', namespace='storage')),

    # Data Layer (Authentication, user management for API Service & Data Layer)
    # Data Layer (Authentication, user management for Data Layer)
    path('api/v1/data-layer/', include('data_layer.urls', namespace='data_layer')),

    # API Service Management (Authentication, user management for API Service)
    path('api/v1/api-service/', include('api_service.urls', namespace='api_service')),

    # Service Authentication (API Service & Data Layer user auth, access requests)
    path('api/v1/service-auth/', include('service_auth.urls', namespace='service_auth')),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

