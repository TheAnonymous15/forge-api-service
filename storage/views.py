# -*- coding: utf-8 -*-
"""
API Service - Storage Views (Stateless Forwarder)
=================================================
Forwards all storage requests to Data Layer.
No models - API Service is stateless.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.forwarder import forward_request


class StorageBucketViewSet(viewsets.ViewSet):
    """
    Storage Bucket ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List storage buckets."""
        return forward_request(request, '/api/v1/storage/buckets/')

    def create(self, request):
        """Create storage bucket."""
        return forward_request(request, '/api/v1/storage/buckets/')

    def retrieve(self, request, pk=None):
        """Get bucket detail."""
        return forward_request(request, f'/api/v1/storage/buckets/{pk}/')

    def update(self, request, pk=None):
        """Update bucket."""
        return forward_request(request, f'/api/v1/storage/buckets/{pk}/')

    def destroy(self, request, pk=None):
        """Delete bucket."""
        return forward_request(request, f'/api/v1/storage/buckets/{pk}/')

    @action(detail=True, methods=['get'])
    def files(self, request, pk=None):
        """List files in bucket."""
        return forward_request(request, f'/api/v1/storage/buckets/{pk}/files/')

    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get bucket statistics."""
        return forward_request(request, f'/api/v1/storage/buckets/{pk}/stats/')


class StoredFileViewSet(viewsets.ViewSet):
    """
    Stored File ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List stored files."""
        return forward_request(request, '/api/v1/storage/files/')

    def create(self, request):
        """Upload file."""
        return forward_request(request, '/api/v1/storage/files/')

    def retrieve(self, request, pk=None):
        """Get file detail."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/')

    def update(self, request, pk=None):
        """Update file metadata."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/')

    def destroy(self, request, pk=None):
        """Delete file."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/')

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Get download URL."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/download/')

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        """Get preview URL."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/preview/')

    @action(detail=True, methods=['post'])
    def copy(self, request, pk=None):
        """Copy file."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/copy/')

    @action(detail=True, methods=['post'])
    def move(self, request, pk=None):
        """Move file."""
        return forward_request(request, f'/api/v1/storage/files/{pk}/move/')

    @action(detail=False, methods=['post'])
    def bulk_upload(self, request):
        """Bulk upload files."""
        return forward_request(request, '/api/v1/storage/files/bulk-upload/')

    @action(detail=False, methods=['post'])
    def bulk_delete(self, request):
        """Bulk delete files."""
        return forward_request(request, '/api/v1/storage/files/bulk-delete/')


class ShareLinkViewSet(viewsets.ViewSet):
    """
    Share Link ViewSet - forwards to Data Layer.
    """
    permission_classes = [IsAuthenticated]

    def list(self, request):
        """List share links."""
        return forward_request(request, '/api/v1/storage/share/')

    def create(self, request):
        """Create share link."""
        return forward_request(request, '/api/v1/storage/share/')

    def retrieve(self, request, pk=None):
        """Get share link detail."""
        return forward_request(request, f'/api/v1/storage/share/{pk}/')

    def destroy(self, request, pk=None):
        """Delete share link."""
        return forward_request(request, f'/api/v1/storage/share/{pk}/')

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoke share link."""
        return forward_request(request, f'/api/v1/storage/share/{pk}/revoke/')

    @action(detail=True, methods=['post'])
    def extend(self, request, pk=None):
        """Extend share link expiry."""
        return forward_request(request, f'/api/v1/storage/share/{pk}/extend/')

