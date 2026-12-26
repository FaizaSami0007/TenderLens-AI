"""Abstract storage interface for private document persistence."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class StoredObjectMetadata:
    """Internal storage metadata (never expose absolute paths in API responses)."""

    storage_key: str
    size_bytes: int


class StorageAdapter(ABC):
    """Abstract private file storage adapter (local dev or future S3-compatible prod)."""

    @abstractmethod
    def save_file(self, storage_key: str, content: bytes) -> StoredObjectMetadata:
        """Persist bytes under a server-generated storage_key."""

    @abstractmethod
    def read_file(self, storage_key: str) -> bytes:
        """Read bytes for an authorized storage_key."""

    @abstractmethod
    def delete_file(self, storage_key: str) -> None:
        """Delete stored object if it exists."""

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Return True if the object exists in storage."""
