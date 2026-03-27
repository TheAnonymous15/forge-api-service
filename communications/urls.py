# -*- coding: utf-8 -*-
"""
Communications API URLs
=======================
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'communications'

router = DefaultRouter()
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'messages', views.MessageViewSet, basename='message')
router.register(r'announcements', views.AnnouncementViewSet, basename='announcement')
router.register(r'email-logs', views.EmailLogViewSet, basename='email-log')
router.register(r'blast-emails', views.BlastEmailViewSet, basename='blast-email')

urlpatterns = [
    path('', include(router.urls)),

    # Email Verification
    path('verify-email/', views.verify_email, name='verify-email'),
    path('resend-verification/', views.resend_verification, name='resend-verification'),

    # Email Sending
    path('send-email/', views.send_email, name='send-email'),
    path('send-bulk-email/', views.send_bulk_email, name='send-bulk-email'),
]

