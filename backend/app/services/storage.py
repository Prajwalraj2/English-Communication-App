"""
Storage Service - Cloudflare R2 Integration
============================================

WHAT IT IS:
-----------
Service for uploading and managing files in Cloudflare R2 (S3-compatible).
Primary use case: Storing AI-generated audio responses.

WHY CLOUDFLARE R2:
------------------
1. Zero egress fees - No charge for data transfer out
2. S3-compatible API - Easy integration, portable code
3. Global CDN - Cloudflare's edge network for low latency
4. Cost-effective - Much cheaper than AWS S3 at scale

USAGE:
------
```python
from app.services.storage import get_storage_service

storage = get_storage_service()
url = await storage.upload_audio(audio_bytes, conversation_id, message_id)
```
"""

import structlog
from datetime import datetime
from typing import Optional
from uuid import uuid4

import aioboto3
from botocore.config import Config

from app.core.config import settings

logger = structlog.get_logger()


class StorageService:
    """
    Cloudflare R2 Storage Service.
    
    Provides async file upload/download operations using S3-compatible API.
    All files are served via Cloudflare's CDN for optimal delivery.
    """

    def __init__(self):
        """Initialize the storage service with R2 configuration."""
        self.session = aioboto3.Session()
        self.bucket = settings.R2_BUCKET_NAME
        self.public_url = settings.R2_PUBLIC_URL
        self.endpoint_url = settings.r2_endpoint_url
        
        # S3 client configuration
        self.client_config = Config(
            signature_version="s3v4",
            retries={"max_attempts": 3, "mode": "standard"},
        )
        
        self._initialized = False
        
        if self.endpoint_url and settings.R2_ACCESS_KEY_ID:
            self._initialized = True
            logger.info(
                "StorageService initialized",
                bucket=self.bucket,
                public_url=self.public_url,
            )
        else:
            logger.warning(
                "StorageService not configured - R2 credentials missing",
                has_account_id=bool(settings.R2_ACCOUNT_ID),
                has_access_key=bool(settings.R2_ACCESS_KEY_ID),
            )

    @property
    def is_configured(self) -> bool:
        """Check if storage service is properly configured."""
        return self._initialized

    def _get_client(self):
        """Get S3 client context manager for R2."""
        return self.session.client(
            "s3",
            endpoint_url=self.endpoint_url,
            aws_access_key_id=settings.R2_ACCESS_KEY_ID,
            aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
            config=self.client_config,
        )

    async def upload_audio(
        self,
        audio_bytes: bytes,
        conversation_id: str,
        message_id: str,
        format: str = "mp3",
    ) -> Optional[str]:
        """
        Upload AI-generated audio to R2 storage.
        
        Organizes files by conversation for easy management and cleanup.
        
        Args:
            audio_bytes: Raw audio data from TTS
            conversation_id: Conversation UUID for organization
            message_id: Message UUID for unique identification
            format: Audio format (default: mp3)
            
        Returns:
            Public URL for the uploaded audio, or None if upload fails
        """
        if not self.is_configured:
            logger.warning("Storage not configured, cannot upload audio")
            return None

        # Build storage key: audio/{conversation_id}/{message_id}.mp3
        key = f"audio/{conversation_id}/{message_id}.{format}"
        
        try:
            async with self._get_client() as s3:
                await s3.put_object(
                    Bucket=self.bucket,
                    Key=key,
                    Body=audio_bytes,
                    ContentType=f"audio/{format}",
                    CacheControl="public, max-age=31536000",  # Cache for 1 year
                )
            
            # Build public URL
            public_url = f"{self.public_url}/{key}"
            
            logger.info(
                "Audio uploaded to R2",
                conversation_id=conversation_id,
                message_id=message_id,
                size_bytes=len(audio_bytes),
                url=public_url,
            )
            
            return public_url
            
        except Exception as e:
            logger.error(
                "Failed to upload audio to R2",
                conversation_id=conversation_id,
                message_id=message_id,
                error=str(e),
            )
            return None

    async def upload_user_audio(
        self,
        audio_bytes: bytes,
        user_id: str,
        conversation_id: str,
        message_id: str,
        format: str = "webm",
    ) -> Optional[str]:
        """
        Upload user-recorded audio to R2 storage.
        
        User audio is stored separately for potential transcription retries
        and conversation history.
        
        Args:
            audio_bytes: Raw audio data from user recording
            user_id: User UUID for organization
            conversation_id: Conversation UUID
            message_id: Message UUID
            format: Audio format (default: webm from browser)
            
        Returns:
            Public URL for the uploaded audio, or None if upload fails
        """
        if not self.is_configured:
            logger.warning("Storage not configured, cannot upload user audio")
            return None

        # Build storage key: user-audio/{user_id}/{conversation_id}/{message_id}.webm
        key = f"user-audio/{user_id}/{conversation_id}/{message_id}.{format}"
        
        try:
            async with self._get_client() as s3:
                await s3.put_object(
                    Bucket=self.bucket,
                    Key=key,
                    Body=audio_bytes,
                    ContentType=f"audio/{format}",
                    CacheControl="private, max-age=86400",  # Cache for 1 day
                )
            
            public_url = f"{self.public_url}/{key}"
            
            logger.info(
                "User audio uploaded to R2",
                user_id=user_id,
                conversation_id=conversation_id,
                size_bytes=len(audio_bytes),
            )
            
            return public_url
            
        except Exception as e:
            logger.error(
                "Failed to upload user audio to R2",
                conversation_id=conversation_id,
                error=str(e),
            )
            return None

    async def delete_audio(self, key: str) -> bool:
        """
        Delete a file from R2 storage.
        
        Args:
            key: Storage key (path) of the file
            
        Returns:
            True if deleted successfully, False otherwise
        """
        if not self.is_configured:
            return False

        try:
            async with self._get_client() as s3:
                await s3.delete_object(Bucket=self.bucket, Key=key)
            
            logger.info("File deleted from R2", key=key)
            return True
            
        except Exception as e:
            logger.error("Failed to delete from R2", key=key, error=str(e))
            return False

    async def delete_conversation_audio(self, conversation_id: str) -> int:
        """
        Delete all audio files for a conversation.
        
        Called when a conversation is deleted to clean up storage.
        
        Args:
            conversation_id: Conversation UUID
            
        Returns:
            Number of files deleted
        """
        if not self.is_configured:
            return 0

        prefix = f"audio/{conversation_id}/"
        deleted_count = 0
        
        try:
            async with self._get_client() as s3:
                # List all objects with the conversation prefix
                paginator = s3.get_paginator("list_objects_v2")
                
                async for page in paginator.paginate(
                    Bucket=self.bucket,
                    Prefix=prefix,
                ):
                    objects = page.get("Contents", [])
                    
                    if objects:
                        # Delete in batches
                        delete_objects = [{"Key": obj["Key"]} for obj in objects]
                        await s3.delete_objects(
                            Bucket=self.bucket,
                            Delete={"Objects": delete_objects},
                        )
                        deleted_count += len(delete_objects)
            
            logger.info(
                "Conversation audio deleted from R2",
                conversation_id=conversation_id,
                files_deleted=deleted_count,
            )
            
            return deleted_count
            
        except Exception as e:
            logger.error(
                "Failed to delete conversation audio",
                conversation_id=conversation_id,
                error=str(e),
            )
            return deleted_count

    async def get_presigned_upload_url(
        self,
        key: str,
        content_type: str = "audio/webm",
        expires_in: int = 300,
    ) -> Optional[str]:
        """
        Generate a presigned URL for direct client upload.
        
        Useful for allowing mobile app to upload audio directly to R2
        without going through the backend.
        
        Args:
            key: Storage key where file will be uploaded
            content_type: MIME type of the file
            expires_in: URL expiration in seconds (default: 5 minutes)
            
        Returns:
            Presigned upload URL, or None if generation fails
        """
        if not self.is_configured:
            return None

        try:
            async with self._get_client() as s3:
                url = await s3.generate_presigned_url(
                    "put_object",
                    Params={
                        "Bucket": self.bucket,
                        "Key": key,
                        "ContentType": content_type,
                    },
                    ExpiresIn=expires_in,
                )
            
            logger.debug("Generated presigned upload URL", key=key)
            return url
            
        except Exception as e:
            logger.error("Failed to generate presigned URL", error=str(e))
            return None


# Singleton instance
_storage_service: Optional[StorageService] = None


def get_storage_service() -> StorageService:
    """
    Get the singleton storage service instance.
    
    Creates the service on first call, reuses it for subsequent calls.
    """
    global _storage_service
    
    if _storage_service is None:
        _storage_service = StorageService()
    
    return _storage_service
