"""Private S3-compatible object storage adapter (Backblaze B2, Cloudflare R2, AWS S3)."""

import hashlib
from pathlib import PurePosixPath
from typing import Any

from app.core.config import get_settings
from app.services.storage.base import StorageAdapter, StoredObjectMetadata


def validate_object_key(storage_key: str) -> str:
    """Validate and normalize a server-generated object key without path traversal."""
    if not storage_key or storage_key.startswith("/") or "\\" in storage_key:
        raise ValueError("Invalid storage key.")
    parts = PurePosixPath(storage_key).parts
    if any(p in ("", ".", "..") for p in parts):
        raise ValueError("Unsafe storage key.")
    return storage_key


def _is_not_found_error(exc: Exception) -> bool:
    response = getattr(exc, "response", None)
    if isinstance(response, dict):
        code = str(response.get("Error", {}).get("Code", ""))
        status = response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        if code in {"NoSuchKey", "404", "NotFound"} or status == 404:
            return True
    return False


class S3StorageAdapter(StorageAdapter):
    """Private S3-compatible storage adapter using s3v4 signatures and private buckets."""

    def __init__(
        self,
        *,
        bucket_name: str | None = None,
        endpoint_url: str | None = None,
        region_name: str | None = None,
        access_key_id: str | None = None,
        secret_access_key: str | None = None,
        presign_expiry_seconds: int | None = None,
        client: Any | None = None,
    ) -> None:
        settings = get_settings()
        self._bucket = (bucket_name if bucket_name is not None else settings.S3_BUCKET_NAME).strip()
        self._presign_expiry = (
            presign_expiry_seconds
            if presign_expiry_seconds is not None
            else settings.S3_PRESIGN_EXPIRY_SECONDS
        )
        if not self._bucket:
            raise ValueError("S3_BUCKET_NAME must be configured for S3StorageAdapter.")

        if client is not None:
            self._client = client
        else:
            try:
                import boto3
                from botocore.config import Config
            except ImportError as exc:
                raise RuntimeError(
                    "boto3 is required when STORAGE_BACKEND='s3'."
                ) from exc

            ep = (endpoint_url if endpoint_url is not None else settings.S3_ENDPOINT_URL).strip()
            reg = (region_name if region_name is not None else settings.S3_REGION).strip()
            key_id = (
                access_key_id
                if access_key_id is not None
                else settings.S3_ACCESS_KEY_ID.get_secret_value()
            ).strip()
            secret = (
                secret_access_key
                if secret_access_key is not None
                else settings.S3_SECRET_ACCESS_KEY.get_secret_value()
            ).strip()

            self._client = boto3.client(
                "s3",
                endpoint_url=ep or None,
                region_name=reg or "us-east-1",
                aws_access_key_id=key_id,
                aws_secret_access_key=secret,
                config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
            )

    def save_file(self, storage_key: str, content: bytes) -> StoredObjectMetadata:
        key = validate_object_key(storage_key)
        if self.exists(key):
            raise FileExistsError("Storage key already exists.")
        sha256_hex = hashlib.sha256(content).hexdigest()
        self._client.put_object(
            Bucket=self._bucket,
            Key=key,
            Body=content,
            ContentType="application/pdf",
            Metadata={"sha256": sha256_hex},
        )
        return StoredObjectMetadata(storage_key=key, size_bytes=len(content))

    def read_file(self, storage_key: str) -> bytes:
        key = validate_object_key(storage_key)
        try:
            obj = self._client.get_object(Bucket=self._bucket, Key=key)
        except Exception as exc:
            if _is_not_found_error(exc):
                raise FileNotFoundError("Stored document not found.") from exc
            raise RuntimeError("Object storage read failed.") from exc
        body = obj["Body"]
        return body.read() if hasattr(body, "read") else bytes(body)

    def delete_file(self, storage_key: str) -> None:
        key = validate_object_key(storage_key)
        self._client.delete_object(Bucket=self._bucket, Key=key)

    def exists(self, storage_key: str) -> bool:
        try:
            key = validate_object_key(storage_key)
        except ValueError:
            return False
        try:
            self._client.head_object(Bucket=self._bucket, Key=key)
            return True
        except Exception as exc:
            if _is_not_found_error(exc):
                return False
            raise RuntimeError("Object storage availability check failed.") from exc

    def generate_presigned_download_url(
        self,
        storage_key: str,
        *,
        expires_in_seconds: int | None = None,
        filename: str | None = None,
    ) -> str:
        """Generate a short-lived private presigned GET URL for an authorized download."""
        key = validate_object_key(storage_key)
        expiry = expires_in_seconds if expires_in_seconds is not None else self._presign_expiry
        if expiry < 30 or expiry > 3600:
            raise ValueError("Presigned URL expiry must be between 30 and 3600 seconds.")
        params: dict[str, Any] = {"Bucket": self._bucket, "Key": key}
        if filename:
            safe_name = filename.replace('"', "").replace("\r", "").replace("\n", "")
            params["ResponseContentDisposition"] = f'attachment; filename="{safe_name}"'
        return str(
            self._client.generate_presigned_url(
                "get_object",
                Params=params,
                ExpiresIn=expiry,
            )
        )

    def generate_presigned_upload_url(
        self,
        storage_key: str,
        *,
        expires_in_seconds: int | None = None,
        content_type: str = "application/pdf",
    ) -> str:
        """Generate a short-lived private presigned PUT URL to bypass 4.5 MB function limits."""
        key = validate_object_key(storage_key)
        expiry = expires_in_seconds if expires_in_seconds is not None else self._presign_expiry
        if expiry < 30 or expiry > 3600:
            raise ValueError("Presigned URL expiry must be between 30 and 3600 seconds.")
        return str(
            self._client.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self._bucket,
                    "Key": key,
                    "ContentType": content_type,
                },
                ExpiresIn=expiry,
            )
        )
