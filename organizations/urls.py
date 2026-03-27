# -*- coding: utf-8 -*-
"""
Organizations API URLs - Stateless
==================================
All routes forward to Data Layer.
"""
from django.urls import path
from . import views

app_name = 'organizations'

urlpatterns = [
    # ═══════════════════════════════════════════════════════════════
    # Partner Authentication (Separate from talent auth)
    # ═══════════════════════════════════════════════════════════════
    path('partners/auth/register/', views.partner_register, name='partner-register'),
    path('partners/auth/login/', views.partner_login, name='partner-login'),
    path('partners/auth/logout/', views.partner_logout, name='partner-logout'),
    path('partners/auth/verify-email/', views.partner_verify_email, name='partner-verify-email'),
    path('partners/auth/resend-verification/', views.partner_resend_verification, name='partner-resend-verification'),
    path('partners/auth/password/reset/', views.partner_password_reset_request, name='partner-password-reset'),
    path('partners/auth/password/reset/confirm/', views.partner_password_reset_confirm, name='partner-password-reset-confirm'),
    path('partners/auth/password/reset/verify-token/', views.partner_password_reset_verify_token, name='partner-password-reset-verify-token'),

    # ═══════════════════════════════════════════════════════════════
    # Industries
    # ═══════════════════════════════════════════════════════════════
    path('industries/', views.industry_list, name='industry-list'),
    path('industries/<uuid:industry_id>/', views.industry_detail, name='industry-detail'),

    # ═══════════════════════════════════════════════════════════════
    # Organizations
    # ═══════════════════════════════════════════════════════════════
    path('', views.organization_list, name='organization-list'),
    path('create/', views.organization_create, name='organization-create'),
    path('my/', views.my_organizations, name='my-organizations'),
    path('<uuid:org_id>/', views.organization_detail, name='organization-detail'),
    path('<uuid:org_id>/update/', views.organization_update, name='organization-update'),
    path('<uuid:org_id>/delete/', views.organization_delete, name='organization-delete'),
    path('<uuid:org_id>/verify/', views.organization_verify, name='organization-verify'),
    path('<uuid:org_id>/follow/', views.organization_follow, name='organization-follow'),
    path('<uuid:org_id>/unfollow/', views.organization_unfollow, name='organization-unfollow'),
    path('<uuid:org_id>/dashboard/', views.organization_dashboard, name='organization-dashboard'),
    path('<uuid:org_id>/analytics/', views.organization_analytics, name='organization-analytics'),

    # Organization members
    path('<uuid:org_id>/members/', views.organization_members, name='organization-members'),
    path('<uuid:org_id>/members/add/', views.organization_add_member, name='organization-add-member'),
    path('<uuid:org_id>/members/<uuid:member_id>/', views.organization_update_member, name='organization-update-member'),
    path('<uuid:org_id>/members/<uuid:member_id>/remove/', views.organization_remove_member, name='organization-remove-member'),

    # Organization locations
    path('<uuid:org_id>/locations/', views.organization_locations, name='organization-locations'),
    path('<uuid:org_id>/locations/add/', views.organization_add_location, name='organization-add-location'),

    # Organization opportunities
    path('<uuid:org_id>/opportunities/', views.organization_opportunities, name='organization-opportunities'),

    # ═══════════════════════════════════════════════════════════════
    # Opportunities
    # ═══════════════════════════════════════════════════════════════
    path('opportunities/', views.opportunity_list, name='opportunity-list'),
    path('opportunities/create/', views.opportunity_create, name='opportunity-create'),
    path('opportunities/<uuid:opportunity_id>/', views.opportunity_detail, name='opportunity-detail'),
    path('opportunities/<uuid:opportunity_id>/update/', views.opportunity_update, name='opportunity-update'),
    path('opportunities/<uuid:opportunity_id>/delete/', views.opportunity_delete, name='opportunity-delete'),
    path('opportunities/<uuid:opportunity_id>/publish/', views.opportunity_publish, name='opportunity-publish'),
    path('opportunities/<uuid:opportunity_id>/close/', views.opportunity_close, name='opportunity-close'),
    path('opportunities/<uuid:opportunity_id>/applications/', views.opportunity_applications, name='opportunity-applications'),
    path('opportunities/slug/<slug:slug>/', views.opportunity_by_slug, name='opportunity-by-slug'),
]

