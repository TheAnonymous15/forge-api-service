# -*- coding: utf-8 -*-
"""
Applications API URLs - Stateless
=================================
All routes forward to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    # Applications
    path('', views.application_list, name='application-list'),
    path('create/', views.application_create, name='application-create'),
    path('my/', views.my_applications, name='my-applications'),
    path('<uuid:application_id>/', views.application_detail, name='application-detail'),
    path('<uuid:application_id>/update/', views.application_update, name='application-update'),
    path('<uuid:application_id>/delete/', views.application_delete, name='application-delete'),
    path('<uuid:application_id>/submit/', views.application_submit, name='application-submit'),
    path('<uuid:application_id>/withdraw/', views.application_withdraw, name='application-withdraw'),
    path('<uuid:application_id>/toggle-star/', views.application_toggle_star, name='application-toggle-star'),
    path('<uuid:application_id>/toggle-archive/', views.application_toggle_archive, name='application-toggle-archive'),
    path('<uuid:application_id>/history/', views.application_status_history, name='application-history'),

    # Interviews
    path('interviews/', views.interview_list, name='interview-list'),
    path('interviews/schedule/', views.interview_schedule, name='interview-schedule'),
    path('interviews/<uuid:interview_id>/', views.interview_detail, name='interview-detail'),
    path('interviews/<uuid:interview_id>/update/', views.interview_update, name='interview-update'),
    path('interviews/<uuid:interview_id>/cancel/', views.interview_cancel, name='interview-cancel'),
    path('interviews/<uuid:interview_id>/confirm/', views.interview_confirm, name='interview-confirm'),

    # Saved opportunities
    path('saved/', views.saved_list, name='saved-list'),
    path('saved/<uuid:opportunity_id>/', views.save_opportunity, name='save-opportunity'),
    path('saved/<uuid:opportunity_id>/remove/', views.unsave_opportunity, name='unsave-opportunity'),
]

