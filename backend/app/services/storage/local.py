"""Private local filesystem storage adapter with path-traversal protection."""

import os
import tempfile
from pathlib import Path

from app.core.config import get_settings
from app.services.storage.base import StorageAdapter, StoredObjectMetadata


class LocalStorageAdapter(StorageAdapter):
    """Stores files privately under UPLOAD_DIR, outside any public web root."""

    def __init__(self, base_dir: str | Path | None = None) -> None:
        raw_dir = base_dir if base_dir is not None else get_settings().UPLOAD_DIR
        self._base_dir = Path(raw_dir).resolve()
        self._base_dir.mkdir(parents=True, exist_ok=True)

    def _resolve_key(self, storage_key: str) -> Path:
        if not storage_key or storage_key.startswith("/") or "\\" in storage_key:
            raise ValueError("Invalid storage key.")
        parts = Path(storage_key).parts
        if any(p in ("", ".", "..") for p in parts):
            raise ValueError("Unsafe storage key.")
        candidate = (self._base_dir / storage_key).resolve()
        try:
            candidate.relative_to(self._base_dir)
        except ValueError as exc:
            raise ValueError("Storage key escapes base directory.") from exc
        return candidate

    def save_file(self, storage_key: str, content: bytes) -> StoredObjectMetadata:
        target = self._resolve_key(storage_key)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError("Storage key already exists.")

        fd, tmp_path = tempfile.mkstemp(dir=target.parent, prefix=".tmp_")
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, target)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise
        return StoredObjectMetadata(storage_key=storage_key, size_bytes=len(content))

    def read_file(self, storage_key: str) -> bytes:
        target = self._resolve_key(storage_key)
        if not target.is_file():
            raise FileNotFoundError("Stored document not found.")
        return target.read_bytes()

    def delete_file(self, storage_key: str) -> None:
        target = self._resolve_key(storage_key)
        if target.is_file():
            target.unlink()

    def exists(self, storage_key: str) -> bool:
        try:
            target = self._resolve_key(storage_key)
            return target.is_file()
        except ValueError:
            return False
