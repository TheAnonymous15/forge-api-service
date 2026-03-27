# -*- coding: utf-8 -*-
"""
API Service - Administration Views
==================================
Request forwarder for administration endpoints.
All requests are forwarded to Data Layer.

NO DATA STORAGE IN API SERVICE.
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from core.forwarder import forward_request


# =============================================================================
# Dashboard & Statistics
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_stats(request):
    """Forward dashboard stats request to Data Layer."""
    return forward_request(request, '/api/v1/administration/dashboard/stats/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def recent_activity(request):
    """Forward recent activity request to Data Layer."""
    return forward_request(request, '/api/v1/administration/dashboard/recent-activity/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def system_health(request):
    """Forward system health request to Data Layer."""
    return forward_request(request, '/api/v1/administration/dashboard/system-health/')


# =============================================================================
# User Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_users_list(request):
    """Forward admin users list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/users/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_user_detail(request, user_id):
    """Forward admin user detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/users/{user_id}/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_user_toggle_status(request, user_id):
    """Forward user toggle status request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/users/{user_id}/toggle-status/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_user_reset_password(request, user_id):
    """Forward user reset password request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/users/{user_id}/reset-password/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_user_verify(request, user_id):
    """Forward user verify request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/users/{user_id}/verify/')


# =============================================================================
# Talent Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_talents_list(request):
    """Forward admin talents list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/talents/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_talent_detail(request, profile_id):
    """Forward admin talent detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/talents/{profile_id}/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_talent_verify(request, profile_id):
    """Forward talent verify request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/talents/{profile_id}/verify/')


# =============================================================================
# Organization Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_organizations_list(request):
    """Forward admin organizations list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/organizations/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_organization_detail(request, org_id):
    """Forward admin organization detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/organizations/{org_id}/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_organization_verify(request, org_id):
    """Forward organization verify request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/organizations/{org_id}/verify/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_organization_toggle_status(request, org_id):
    """Forward organization toggle status request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/organizations/{org_id}/toggle-status/')


# =============================================================================
# Opportunity Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_opportunities_list(request):
    """Forward admin opportunities list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/opportunities/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_opportunity_detail(request, opp_id):
    """Forward admin opportunity detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/opportunities/{opp_id}/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_opportunity_toggle_status(request, opp_id):
    """Forward opportunity toggle status request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/opportunities/{opp_id}/toggle-status/')


# =============================================================================
# Application Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_applications_list(request):
    """Forward admin applications list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/applications/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_application_detail(request, app_id):
    """Forward admin application detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/applications/{app_id}/')


# =============================================================================
# Communications Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_notifications_list(request):
    """Forward admin notifications list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/notifications/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_send_notification(request):
    """Forward send notification request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/send-notification/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_email_logs(request):
    """Forward email logs request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/email-logs/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_send_email(request):
    """Forward send email request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/send-email/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_blast_email(request):
    """Forward blast email request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/blast-email/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_newsletters(request):
    """Forward newsletters request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/newsletters/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_email_templates(request):
    """Forward email templates request to Data Layer."""
    return forward_request(request, '/api/v1/administration/communications/templates/')


# =============================================================================
# Website Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_waitlist(request):
    """Forward waitlist request to Data Layer."""
    return forward_request(request, '/api/v1/administration/website/waitlist/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_partners(request):
    """Forward partners request to Data Layer."""
    return forward_request(request, '/api/v1/administration/website/partners/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_contacts(request):
    """Forward contacts request to Data Layer."""
    return forward_request(request, '/api/v1/administration/website/contacts/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_blog_posts(request):
    """Forward blog posts request to Data Layer."""
    return forward_request(request, '/api/v1/administration/website/blog/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_blog_post_detail(request, post_id):
    """Forward blog post detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/website/blog/{post_id}/')


# =============================================================================
# Announcements
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_announcements_list(request):
    """Forward announcements list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/announcements/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_announcement_create(request):
    """Forward announcement create request to Data Layer."""
    return forward_request(request, '/api/v1/administration/announcements/create/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_announcement_detail(request, ann_id):
    """Forward announcement detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/announcements/{ann_id}/')


@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def admin_announcement_delete(request, ann_id):
    """Forward announcement delete request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/announcements/{ann_id}/delete/')


# =============================================================================
# Admin User Management
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_admins_list(request):
    """Forward admin users list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/admin-users/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_admin_create(request):
    """Forward admin create request to Data Layer."""
    return forward_request(request, '/api/v1/administration/admin-users/create/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_admin_detail(request, admin_id):
    """Forward admin detail request to Data Layer."""
    return forward_request(request, f'/api/v1/administration/admin-users/{admin_id}/')


# =============================================================================
# Reports & Export
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_reports_users(request):
    """Forward user reports request to Data Layer."""
    return forward_request(request, '/api/v1/administration/reports/users/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_reports_organizations(request):
    """Forward organization reports request to Data Layer."""
    return forward_request(request, '/api/v1/administration/reports/organizations/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_reports_applications(request):
    """Forward application reports request to Data Layer."""
    return forward_request(request, '/api/v1/administration/reports/applications/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_reports_export(request):
    """Forward reports export request to Data Layer."""
    return forward_request(request, '/api/v1/administration/reports/export/')


# =============================================================================
# System Settings
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_settings_list(request):
    """Forward settings list request to Data Layer."""
    return forward_request(request, '/api/v1/administration/settings/')


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_settings_update(request):
    """Forward settings update request to Data Layer."""
    return forward_request(request, '/api/v1/administration/settings/update/')


# =============================================================================
# DevOps
# =============================================================================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_devops_services(request):
    """Forward DevOps services request to Data Layer."""
    return forward_request(request, '/api/v1/administration/devops/services/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_devops_logs(request):
    """Forward DevOps logs request to Data Layer."""
    return forward_request(request, '/api/v1/administration/devops/logs/')


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_devops_deployments(request):
    """Forward DevOps deployments request to Data Layer."""
    return forward_request(request, '/api/v1/administration/devops/deployments/')


# =============================================================================
# ViewSets - Forward to Data Layer REST endpoints
# =============================================================================

from rest_framework import viewsets
from rest_framework.response import Response as DRFResponse


class ForwarderViewSet(viewsets.ViewSet):
    """Base viewset that forwards all requests to Data Layer."""

    base_endpoint = ''  # Override in subclasses

    def list(self, request):
        """Forward list request."""
        return forward_request(request, f'{self.base_endpoint}/')

    def create(self, request):
        """Forward create request."""
        return forward_request(request, f'{self.base_endpoint}/')

    def retrieve(self, request, pk=None):
        """Forward retrieve request."""
        return forward_request(request, f'{self.base_endpoint}/{pk}/')

    def update(self, request, pk=None):
        """Forward update request."""
        return forward_request(request, f'{self.base_endpoint}/{pk}/')

    def partial_update(self, request, pk=None):
        """Forward partial update request."""
        return forward_request(request, f'{self.base_endpoint}/{pk}/')

    def destroy(self, request, pk=None):
        """Forward destroy request."""
        return forward_request(request, f'{self.base_endpoint}/{pk}/')


class StaffRoleViewSet(ForwarderViewSet):
    """Forward staff role requests to Data Layer."""
    base_endpoint = '/api/v1/administration/roles'
    permission_classes = [IsAdminUser]


class StaffRoleAssignmentViewSet(ForwarderViewSet):
    """Forward role assignment requests to Data Layer."""
    base_endpoint = '/api/v1/administration/role-assignments'
    permission_classes = [IsAdminUser]


class FeatureFlagViewSet(ForwarderViewSet):
    """Forward feature flag requests to Data Layer."""
    base_endpoint = '/api/v1/administration/feature-flags'
    permission_classes = [IsAdminUser]


class AdminAuditLogViewSet(ForwarderViewSet):
    """Forward audit log requests to Data Layer."""
    base_endpoint = '/api/v1/administration/audit-logs'
    permission_classes = [IsAdminUser]


class SupportTicketViewSet(ForwarderViewSet):
    """Forward support ticket requests to Data Layer."""
    base_endpoint = '/api/v1/administration/support-tickets'
    permission_classes = [IsAuthenticated]

