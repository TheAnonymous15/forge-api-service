# -*- coding: utf-8 -*-
"""
ForgeForth Africa API Service - Service Auth URLs
=================================================
Service authentication and access request endpoints.
Forwards requests to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'service_auth'

urlpatterns = [
    # API Service Authentication
    path('api-service/login/', views.api_service_login, name='api-service-login'),
    path('api-service/verify/', views.api_service_verify, name='api-service-verify'),
    path('api-service/users/', views.api_service_users, name='api-service-users'),
    path('api-service/users/<uuid:user_id>/', views.api_service_user_manage, name='api-service-user-manage'),

    # Data Layer Authentication
    path('data-layer/login/', views.data_layer_login, name='data-layer-login'),
    path('data-layer/verify/', views.data_layer_verify, name='data-layer-verify'),
    path('data-layer/users/', views.data_layer_users, name='data-layer-users'),
    path('data-layer/users/<uuid:user_id>/', views.data_layer_user_manage, name='data-layer-user-manage'),

    # Access Requests
    path('access-request/', views.create_access_request, name='access-request'),
    path('access-requests/', views.list_access_requests, name='access-requests'),
    path('access-requests/create/', views.create_access_request, name='access-request-create'),
    path('access-requests/<uuid:request_id>/', views.get_access_request, name='access-request-detail'),
    path('access-requests/<uuid:request_id>/approve/', views.approve_access_request, name='access-request-approve'),
    path('access-requests/<uuid:request_id>/reject/', views.reject_access_request, name='access-request-reject'),
]

