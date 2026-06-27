"""
Application Services Module
===========================

Contains business services that handle cross-cutting concerns:
- Storage (R2/S3 file uploads)
- Email (AWS SES)
- Notifications (Firebase FCM)
"""

from app.services.storage import StorageService, get_storage_service

__all__ = ["StorageService", "get_storage_service"]
