# -*- coding: utf-8 -*-
"""
ForgeForth Africa - Data Layer URL Configuration
=================================================
All data layer endpoints for authentication, user management,
and access requests. The API Service is the single entry point.
"""
from django.urls import path
from . import views

app_name = 'data_layer'

urlpatterns = [
    # ==========================================================================
    # Authentication Endpoints
    # ==========================================================================

    # API Service User Authentication
    path('auth/api-service/login/', views.api_service_login, name='api-service-login'),
    path('auth/api-service/logout/', views.api_service_logout, name='api-service-logout'),
    path('auth/api-service/verify/', views.api_service_verify, name='api-service-verify'),
    path('auth/api-service/refresh/', views.api_service_refresh, name='api-service-refresh'),
    path('auth/api-service/session/', views.api_service_session, name='api-service-session'),

    # Data Layer User Authentication
    path('auth/data-layer/login/', views.data_layer_login, name='data-layer-login'),
    path('auth/data-layer/logout/', views.data_layer_logout, name='data-layer-logout'),
    path('auth/data-layer/change-password/', views.data_layer_change_password, name='data-layer-change-password'),
    path('auth/data-layer/verify/', views.data_layer_verify, name='data-layer-verify'),
    path('auth/data-layer/refresh/', views.data_layer_refresh, name='data-layer-refresh'),
    path('auth/data-layer/session/', views.data_layer_session, name='data-layer-session'),

    # ==========================================================================
    # Registration Endpoints
    # ==========================================================================

    # API Service User Registration
    path('register/api-service/', views.api_service_register, name='api-service-register'),
    path('register/api-service/verify-email/', views.api_service_verify_email, name='api-service-verify-email'),
    path('register/api-service/resend-verification/', views.api_service_resend_verification, name='api-service-resend-verification'),

    # Data Layer User Registration
    path('register/data-layer/', views.data_layer_register, name='data-layer-register'),
    path('register/data-layer/verify-email/', views.data_layer_verify_email, name='data-layer-verify-email'),
    path('register/data-layer/resend-verification/', views.data_layer_resend_verification, name='data-layer-resend-verification'),

    # ==========================================================================
    # Access Request Endpoints
    # ==========================================================================

    # Submit Access Request
    path('access-requests/', views.access_request_create, name='access-request-create'),
    path('access-requests/list/', views.access_request_list, name='access-request-list'),
    path('access-requests/pending/', views.access_request_pending, name='access-request-pending'),
    path('access-requests/my-requests/', views.access_request_my_requests, name='access-request-my-requests'),
    path('access-requests/<uuid:request_id>/', views.access_request_detail, name='access-request-detail'),
    path('access-requests/<uuid:request_id>/approve/', views.access_request_approve, name='access-request-approve'),
    path('access-requests/<uuid:request_id>/reject/', views.access_request_reject, name='access-request-reject'),
    path('access-requests/<uuid:request_id>/cancel/', views.access_request_cancel, name='access-request-cancel'),
    path('access-requests/<uuid:request_id>/delete/', views.access_request_delete, name='access-request-delete'),
    path('access-requests/<uuid:request_id>/resend/', views.access_request_resend, name='access-request-resend'),

    # ==========================================================================
    # API Service User Management Endpoints
    # ==========================================================================

    # List & Create
    path('users/api-service/', views.api_service_user_list, name='api-service-user-list'),
    path('users/api-service/create/', views.api_service_user_create, name='api-service-user-create'),
    path('users/api-service/search/', views.api_service_user_search, name='api-service-user-search'),
    path('users/api-service/export/', views.api_service_user_export, name='api-service-user-export'),
    path('users/api-service/bulk-action/', views.api_service_user_bulk_action, name='api-service-user-bulk-action'),

    # Single User Operations
    path('users/api-service/<uuid:user_id>/', views.api_service_user_detail, name='api-service-user-detail'),
    path('users/api-service/<uuid:user_id>/update/', views.api_service_user_update, name='api-service-user-update'),
    path('users/api-service/<uuid:user_id>/delete/', views.api_service_user_delete, name='api-service-user-delete'),
    path('users/api-service/<uuid:user_id>/status/', views.api_service_user_status, name='api-service-user-status'),
    path('users/api-service/<uuid:user_id>/activate/', views.api_service_user_activate, name='api-service-user-activate'),
    path('users/api-service/<uuid:user_id>/deactivate/', views.api_service_user_deactivate, name='api-service-user-deactivate'),
    path('users/api-service/<uuid:user_id>/suspend/', views.api_service_user_suspend, name='api-service-user-suspend'),
    path('users/api-service/<uuid:user_id>/restore/', views.api_service_user_restore, name='api-service-user-restore'),
    path('users/api-service/<uuid:user_id>/reset-password/', views.api_service_user_reset_password, name='api-service-user-reset-password'),
    path('users/api-service/<uuid:user_id>/change-role/', views.api_service_user_change_role, name='api-service-user-change-role'),
    path('users/api-service/<uuid:user_id>/permissions/', views.api_service_user_permissions, name='api-service-user-permissions'),
    path('users/api-service/<uuid:user_id>/activity/', views.api_service_user_activity, name='api-service-user-activity'),
    path('users/api-service/<uuid:user_id>/sessions/', views.api_service_user_sessions, name='api-service-user-sessions'),
    path('users/api-service/<uuid:user_id>/revoke-sessions/', views.api_service_user_revoke_sessions, name='api-service-user-revoke-sessions'),

    # ==========================================================================
    # Data Layer User Management Endpoints
    # ==========================================================================

    # List & Create
    path('users/data-layer/', views.data_layer_user_list, name='data-layer-user-list'),
    path('users/data-layer/create/', views.data_layer_user_create, name='data-layer-user-create'),
    path('users/data-layer/search/', views.data_layer_user_search, name='data-layer-user-search'),
    path('users/data-layer/export/', views.data_layer_user_export, name='data-layer-user-export'),
    path('users/data-layer/bulk-action/', views.data_layer_user_bulk_action, name='data-layer-user-bulk-action'),

    # Single User Operations
    path('users/data-layer/<uuid:user_id>/', views.data_layer_user_detail, name='data-layer-user-detail'),
    path('users/data-layer/<uuid:user_id>/update/', views.data_layer_user_update, name='data-layer-user-update'),
    path('users/data-layer/<uuid:user_id>/delete/', views.data_layer_user_delete, name='data-layer-user-delete'),
    path('users/data-layer/<uuid:user_id>/status/', views.data_layer_user_status, name='data-layer-user-status'),
    path('users/data-layer/<uuid:user_id>/activate/', views.data_layer_user_activate, name='data-layer-user-activate'),
    path('users/data-layer/<uuid:user_id>/deactivate/', views.data_layer_user_deactivate, name='data-layer-user-deactivate'),
    path('users/data-layer/<uuid:user_id>/suspend/', views.data_layer_user_suspend, name='data-layer-user-suspend'),
    path('users/data-layer/<uuid:user_id>/restore/', views.data_layer_user_restore, name='data-layer-user-restore'),
    path('users/data-layer/<uuid:user_id>/reset-password/', views.data_layer_user_reset_password, name='data-layer-user-reset-password'),
    path('users/data-layer/<uuid:user_id>/change-role/', views.data_layer_user_change_role, name='data-layer-user-change-role'),
    path('users/data-layer/<uuid:user_id>/permissions/', views.data_layer_user_permissions, name='data-layer-user-permissions'),
    path('users/data-layer/<uuid:user_id>/activity/', views.data_layer_user_activity, name='data-layer-user-activity'),
    path('users/data-layer/<uuid:user_id>/sessions/', views.data_layer_user_sessions, name='data-layer-user-sessions'),
    path('users/data-layer/<uuid:user_id>/revoke-sessions/', views.data_layer_user_revoke_sessions, name='data-layer-user-revoke-sessions'),

    # ==========================================================================
    # Password Management
    # ==========================================================================

    path('password/forgot/', views.password_forgot, name='password-forgot'),
    path('password/reset/', views.password_reset, name='password-reset'),
    path('password/reset/verify/', views.password_reset_verify, name='password-reset-verify'),
    path('password/change/', views.password_change, name='password-change'),
    path('password/validate/', views.password_validate, name='password-validate'),

    # ==========================================================================
    # Role & Permission Management
    # ==========================================================================

    path('roles/', views.role_list, name='role-list'),
    path('roles/create/', views.role_create, name='role-create'),
    path('roles/<str:role_name>/', views.role_detail, name='role-detail'),
    path('roles/<str:role_name>/update/', views.role_update, name='role-update'),
    path('roles/<str:role_name>/delete/', views.role_delete, name='role-delete'),
    path('roles/<str:role_name>/permissions/', views.role_permissions, name='role-permissions'),

    path('permissions/', views.permission_list, name='permission-list'),
    path('permissions/categories/', views.permission_categories, name='permission-categories'),

    # ==========================================================================
    # Audit & Activity Logs
    # ==========================================================================

    path('audit/logs/', views.audit_log_list, name='audit-log-list'),
    path('audit/logs/<uuid:log_id>/', views.audit_log_detail, name='audit-log-detail'),
    path('audit/user/<uuid:user_id>/', views.audit_user_history, name='audit-user-history'),
    path('audit/export/', views.audit_export, name='audit-export'),

    # ==========================================================================
    # Session Management
    # ==========================================================================

    path('sessions/', views.session_list, name='session-list'),
    path('sessions/active/', views.session_active, name='session-active'),
    path('sessions/<str:session_id>/revoke/', views.session_revoke, name='session-revoke'),
    path('sessions/revoke-all/', views.session_revoke_all, name='session-revoke-all'),

    # ==========================================================================
    # Health & Status
    # ==========================================================================

    path('health/', views.data_layer_health, name='data-layer-health'),
    path('status/', views.data_layer_status, name='data-layer-status'),
    path('metrics/', views.data_layer_metrics, name='data-layer-metrics'),
]

