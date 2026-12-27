"""Private document storage package exports and environment-aware factory."""

from app.core.config import get_settings
from app.services.storage.base import StorageAdapter, StoredObjectMetadata
from app.services.storage.local import LocalStorageAdapter
from app.services.storage.s3 import S3StorageAdapter


def get_storage_adapter() -> StorageAdapter:
    """Return the configured storage adapter; never silently fall back to local disk in prod."""
    settings = get_settings()
    if settings.STORAGE_BACKEND == "s3":
        return S3StorageAdapter()
    if settings.APP_ENV == "production" and not settings.ALLOW_LOCAL_STORAGE_IN_PROD:
        raise RuntimeError(
            "STORAGE_BACKEND='s3' is required in production; refusing to fall back to local disk."
        )
    return LocalStorageAdapter()


__all__ = [
    "LocalStorageAdapter",
    "S3StorageAdapter",
    "StorageAdapter",
    "StoredObjectMetadata",
    "get_storage_adapter",
]
