"""Private S3-compatible object storage adapter (Backblaze B2, Cloudflare R2, AWS S3)."""

import hashlib
import logging
import re
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import urlparse

from app.core.config import get_settings
from app.services.storage.base import StorageAdapter, StoredObjectMetadata

logger = logging.getLogger(__name__)


_VALID_REGION_RE = re.compile(r"^(?![0-9]+$)(?!-)[a-zA-Z0-9-]{1,63}(?<!-)$")
_B2_ENDPOINT_REGION_RE = re.compile(r"^s3\.([a-zA-Z0-9-]+)\.backblazeb2\.com$", re.IGNORECASE)


def _strip_wrapping_quotes(value: str) -> str:
    """Trim whitespace and accidental wrapping single/double quotes from env values."""
    cleaned = value.strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {'"', "'"}:
        return cleaned[1:-1].strip()
    return cleaned


def _extract_region_from_url_or_host(value: str) -> str | None:
    """Extract region label from a Backblaze B2 host or URL."""
    candidate = _strip_wrapping_quotes(value)
    if not candidate:
        return None
    host = (urlparse(candidate).hostname or candidate.split("/")[0]).strip()
    match = _B2_ENDPOINT_REGION_RE.match(host)
    if match and _VALID_REGION_RE.match(match.group(1)):
        return match.group(1)
    return None


def normalize_s3_region(raw_region: str, endpoint_url: str = "") -> str:
    """Normalize S3/B2 region so botocore never fails on quotes or host-formatted values."""
    cleaned = _strip_wrapping_quotes(raw_region)
    if cleaned and _VALID_REGION_RE.match(cleaned):
        return cleaned
    if cleaned:
        from_region_host = _extract_region_from_url_or_host(cleaned)
        if from_region_host:
            logger.warning("s3.region_normalized source=region_host")
            return from_region_host
    from_endpoint = _extract_region_from_url_or_host(endpoint_url)
    if from_endpoint:
        if cleaned:
            logger.warning("s3.region_normalized source=endpoint_fallback")
        return from_endpoint
    if cleaned:
        raise ValueError("Invalid S3_REGION format; expected a region label such as 'us-east-005'.")
    return "us-east-1"


def _build_s3_config(config_cls: Any) -> Any:
    """Build a botocore Config compatible with Backblaze B2 across botocore 1.35+."""
    base_kwargs: dict[str, Any] = {
        "signature_version": "s3v4",
        "s3": {"addressing_style": "path"},
    }
    try:
        return config_cls(
            **base_kwargs,
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        )
    except TypeError:
        return config_cls(**base_kwargs)


def validate_object_key(storage_key: str) -> str:
    """Validate and normalize a server-generated object key without path traversal."""
    if not storage_key or storage_key.startswith("/") or "\\" in storage_key:
        raise ValueError("Invalid storage key.")
    parts = PurePosixPath(storage_key).parts
    if any(p in ("", ".", "..") for p in parts):
        raise ValueError("Unsafe storage key.")
    return storage_key


def _safe_s3_error_meta(exc: Exception) -> tuple[str, int | None]:
    """Extract sanitized S3 error code and HTTP status without logging secrets."""
    response = getattr(exc, "response", None)
    if isinstance(response, dict):
        code = str(response.get("Error", {}).get("Code", "") or type(exc).__name__)
        status_code = response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        return code, int(status_code) if status_code is not None else None
    return type(exc).__name__, None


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
        raw_bucket = bucket_name if bucket_name is not None else settings.S3_BUCKET_NAME
        self._bucket = _strip_wrapping_quotes(raw_bucket)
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

            ep = _strip_wrapping_quotes(
                endpoint_url if endpoint_url is not None else settings.S3_ENDPOINT_URL
            )
            reg = normalize_s3_region(
                region_name if region_name is not None else settings.S3_REGION,
                endpoint_url=ep,
            )
            key_id = _strip_wrapping_quotes(
                access_key_id
                if access_key_id is not None
                else settings.S3_ACCESS_KEY_ID.get_secret_value()
            )
            secret = _strip_wrapping_quotes(
                secret_access_key
                if secret_access_key is not None
                else settings.S3_SECRET_ACCESS_KEY.get_secret_value()
            )

            try:
                self._client = boto3.client(
                    "s3",
                    endpoint_url=ep or None,
                    region_name=reg,
                    aws_access_key_id=key_id,
                    aws_secret_access_key=secret,
                    config=_build_s3_config(Config),
                )
            except Exception as exc:
                logger.warning("s3.client_init_failed exc_type=%s", type(exc).__name__)
                raise

    def save_file(self, storage_key: str, content: bytes) -> StoredObjectMetadata:
        key = validate_object_key(storage_key)
        if self.exists(key):
            raise FileExistsError("Storage key already exists.")
        sha256_hex = hashlib.sha256(content).hexdigest()
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=content,
                ContentType="application/pdf",
                Metadata={"sha256": sha256_hex},
            )
        except Exception as exc:
            err_code, http_status = _safe_s3_error_meta(exc)
            logger.warning(
                "s3.operation_failed op=put_object error_code=%s http_status=%s",
                err_code,
                http_status,
            )
            raise RuntimeError("Object storage write failed.") from exc
        return StoredObjectMetadata(storage_key=key, size_bytes=len(content))

    def read_file(self, storage_key: str) -> bytes:
        key = validate_object_key(storage_key)
        try:
            obj = self._client.get_object(Bucket=self._bucket, Key=key)
        except Exception as exc:
            if _is_not_found_error(exc):
                raise FileNotFoundError("Stored document not found.") from exc
            err_code, http_status = _safe_s3_error_meta(exc)
            logger.warning(
                "s3.operation_failed op=get_object error_code=%s http_status=%s",
                err_code,
                http_status,
            )
            raise RuntimeError("Object storage read failed.") from exc
        body = obj["Body"]
        return body.read() if hasattr(body, "read") else bytes(body)

    def delete_file(self, storage_key: str) -> None:
        key = validate_object_key(storage_key)
        try:
            self._client.delete_object(Bucket=self._bucket, Key=key)
        except Exception as exc:
            err_code, http_status = _safe_s3_error_meta(exc)
            logger.warning(
                "s3.operation_failed op=delete_object error_code=%s http_status=%s",
                err_code,
                http_status,
            )
            raise RuntimeError("Object storage delete failed.") from exc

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
            err_code, http_status = _safe_s3_error_meta(exc)
            logger.warning(
                "s3.operation_failed op=head_object error_code=%s http_status=%s",
                err_code,
                http_status,
            )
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
