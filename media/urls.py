# -*- coding: utf-8 -*-
"""
Media API URLs - Stateless
==========================
All routes forward to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'media'

urlpatterns = [
    # Media files
    path('', views.media_list, name='media-list'),
    path('upload/', views.media_upload, name='media-upload'),
    path('<uuid:media_id>/', views.media_detail, name='media-detail'),
    path('<uuid:media_id>/delete/', views.media_delete, name='media-delete'),
    path('<uuid:media_id>/process/', views.media_process, name='media-process'),

    # Documents
    path('documents/', views.document_list, name='document-list'),
    path('documents/upload/', views.document_upload, name='document-upload'),
    path('documents/stats/', views.document_stats, name='document-stats'),
    path('documents/<uuid:document_id>/', views.document_detail, name='document-detail'),
    path('documents/<uuid:document_id>/delete/', views.document_delete, name='document-delete'),
    path('documents/<uuid:document_id>/set-primary/', views.document_set_primary, name='document-set-primary'),
    path('documents/<uuid:document_id>/rename/', views.document_rename, name='document-rename'),
    path('documents/<uuid:document_id>/preview/', views.document_preview, name='document-preview'),
    path('documents/<uuid:document_id>/download/', views.document_download, name='document-download'),
    path('documents/<uuid:document_id>/update/', views.document_update, name='document-update'),

    # Resume Builder
    path('resume/', views.resume_get, name='resume-get'),
    path('resume/save/', views.resume_save, name='resume-save'),
    path('resume/analyze/', views.resume_analyze, name='resume-analyze'),
    path('resume/suggestions/', views.resume_suggestions, name='resume-suggestions'),
    path('resume/export/pdf/', views.resume_export_pdf, name='resume-export-pdf'),
    path('resume/export/html/', views.resume_export_html, name='resume-export-html'),

    # Processing jobs
    path('jobs/', views.job_list, name='job-list'),
    path('jobs/<uuid:job_id>/status/', views.job_status, name='job-status'),
]
