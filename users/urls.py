# -*- coding: utf-8 -*-
"""
Users API URLs - Stateless
==========================
All routes forward to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # User Management
    path('', views.user_list, name='user-list'),
    path('me/', views.user_me, name='user-me'),
    path('stats/', views.user_stats, name='user-stats'),
    path('search/', views.user_search, name='user-search'),
    path('<uuid:user_id>/', views.user_detail, name='user-detail'),
    path('<uuid:user_id>/update/', views.user_update, name='user-update'),
    path('<uuid:user_id>/deactivate/', views.user_deactivate, name='user-deactivate'),
    path('<uuid:user_id>/reactivate/', views.user_reactivate, name='user-reactivate'),
    path('<uuid:user_id>/delete/', views.user_delete, name='user-delete'),
    path('<uuid:user_id>/verify-email/', views.user_verify_email, name='user-verify-email'),
    path('<uuid:user_id>/change-role/', views.user_change_role, name='user-change-role'),
    path('me/deactivate/', views.user_deactivate, name='me-deactivate'),
]

