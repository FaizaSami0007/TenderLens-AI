"""Storage service package."""

from app.services.storage.base import StorageAdapter, StoredObjectMetadata
from app.services.storage.local import LocalStorageAdapter

__all__ = ["LocalStorageAdapter", "StorageAdapter", "StoredObjectMetadata"]
