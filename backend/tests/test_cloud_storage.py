"""Cloud object storage adapter and production configuration tests."""

from io import BytesIO
from typing import Any

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.services.storage import (
    LocalStorageAdapter,
    S3StorageAdapter,
    get_storage_adapter,
)
from app.services.storage.s3 import (
    _build_s3_config,
    normalize_s3_region,
    validate_object_key,
)


class _NotFoundError(Exception):
    def __init__(self) -> None:
        super().__init__("Not found")
        self.response = {
            "Error": {"Code": "NoSuchKey"},
            "ResponseMetadata": {"HTTPStatusCode": 404},
        }


class _FakeS3Client:
    def __init__(self) -> None:
        self.objects: dict[tuple[str, str], dict[str, Any]] = {}
        self.fail_reads = False

    def put_object(self, **kwargs: Any) -> dict[str, Any]:
        self.objects[(kwargs["Bucket"], kwargs["Key"])] = {
            "Body": kwargs["Body"],
            "ContentType": kwargs.get("ContentType"),
            "Metadata": kwargs.get("Metadata", {}),
        }
        return {"ETag": '"fake-etag"'}

    def get_object(self, **kwargs: Any) -> dict[str, Any]:
        if self.fail_reads:
            raise RuntimeError("S3 outage")
        entry = self.objects.get((kwargs["Bucket"], kwargs["Key"]))
        if entry is None:
            raise _NotFoundError()
        return {"Body": BytesIO(entry["Body"])}

    def head_object(self, **kwargs: Any) -> dict[str, Any]:
        if (kwargs["Bucket"], kwargs["Key"]) not in self.objects:
            raise _NotFoundError()
        return {"ContentLength": len(self.objects[(kwargs["Bucket"], kwargs["Key"])]["Body"])}

    def delete_object(self, **kwargs: Any) -> dict[str, Any]:
        self.objects.pop((kwargs["Bucket"], kwargs["Key"]), None)
        return {}

    def generate_presigned_url(
        self, operation: str, *, Params: dict[str, Any], ExpiresIn: int
    ) -> str:
        return (
            f"https://s3.example.test/{Params['Bucket']}/{Params['Key']}"
            f"?op={operation}&expires={ExpiresIn}"
        )


def test_s3_settings_validation_requires_credentials_and_https() -> None:
    """STORAGE_BACKEND='s3' must fail fast if bucket, HTTPS endpoint, or credentials are missing."""
    with pytest.raises(ValidationError):
        Settings(_env_file=None, STORAGE_BACKEND="s3")

    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            STORAGE_BACKEND="s3",
            S3_BUCKET_NAME="tenderlens-private",
            S3_ENDPOINT_URL="http://insecure.example.com",
            S3_ACCESS_KEY_ID="key-id",
            S3_SECRET_ACCESS_KEY="secret-key",
        )

    valid = Settings(
        _env_file=None,
        STORAGE_BACKEND="s3",
        S3_BUCKET_NAME="tenderlens-private",
        S3_ENDPOINT_URL="https://s3.us-west-004.backblazeb2.com",
        S3_REGION="us-west-004",
        S3_ACCESS_KEY_ID="key-id",
        S3_SECRET_ACCESS_KEY="secret-key",
    )
    assert valid.STORAGE_BACKEND == "s3"
    assert "secret-key" not in repr(valid)


def test_production_refuses_silent_local_disk_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    """Production must never silently fall back to local disk when S3 is not configured."""
    from app.core import config as config_mod

    prod_settings = Settings(
        _env_file=None,
        APP_ENV="production",
        JWT_SECRET_KEY="a" * 40,
        FRONTEND_ORIGIN="https://tenderlens-ai-eight.vercel.app",
        STORAGE_BACKEND="local",
    )
    monkeypatch.setattr(config_mod, "get_settings", lambda: prod_settings)
    import app.services.storage as storage_mod

    monkeypatch.setattr(storage_mod, "get_settings", lambda: prod_settings)
    with pytest.raises(RuntimeError, match="refusing to fall back to local disk"):
        get_storage_adapter()


def test_dev_uses_local_storage_adapter_by_default() -> None:
    """Development environment continues using LocalStorageAdapter by default."""
    adapter = get_storage_adapter()
    assert isinstance(adapter, LocalStorageAdapter)


def test_s3_adapter_upload_read_exists_delete_and_presign() -> None:
    """S3StorageAdapter supports private upload, read, delete, exists, and bounded presign."""
    fake = _FakeS3Client()
    adapter = S3StorageAdapter(bucket_name="tenderlens-private", client=fake)
    key = "companies/comp-1/tenders/doc-1.pdf"
    payload = b"%PDF-1.4\nhello"

    meta = adapter.save_file(key, payload)
    assert meta.storage_key == key
    assert meta.size_bytes == len(payload)
    assert adapter.exists(key) is True
    assert adapter.read_file(key) == payload

    with pytest.raises(FileExistsError):
        adapter.save_file(key, payload)

    url = adapter.generate_presigned_download_url(key, expires_in_seconds=120, filename='r"fp.pdf')
    assert "https://s3.example.test/tenderlens-private/" in url
    assert "expires=120" in url

    put_url = adapter.generate_presigned_upload_url(key, expires_in_seconds=180)
    assert "op=put_object" in put_url
    assert "expires=180" in put_url

    with pytest.raises(ValueError):
        adapter.generate_presigned_download_url(key, expires_in_seconds=10)

    adapter.delete_file(key)
    assert adapter.exists(key) is False
    with pytest.raises(FileNotFoundError):
        adapter.read_file(key)


def test_s3_adapter_rejects_traversal_and_surfaces_outage() -> None:
    """S3StorageAdapter blocks traversal keys and fails clearly on provider outages."""
    fake = _FakeS3Client()
    adapter = S3StorageAdapter(bucket_name="tenderlens-private", client=fake)

    for bad_key in ("", "/etc/passwd", "../secret.pdf", "companies\\a.pdf"):
        with pytest.raises(ValueError):
            validate_object_key(bad_key)
        assert adapter.exists(bad_key) is False

    fake.fail_reads = True
    with pytest.raises(RuntimeError, match="Object storage read failed"):
        adapter.read_file("companies/comp-1/tenders/doc-1.pdf")


def test_s3_adapter_put_failure_logs_sanitized_code_and_exception_handler_logs_request_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mocked S3 failure logs sanitized code; 500 handler logs request_id without secrets."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from app.core.exceptions import register_exception_handlers

    class _S3ClientError(Exception):
        def __init__(self, code: str, status_code: int) -> None:
            self.response = {
                "Error": {"Code": code},
                "ResponseMetadata": {"HTTPStatusCode": status_code},
            }

    class _FailingPutClient(_FakeS3Client):
        def put_object(self, **kwargs: object) -> None:
            raise _S3ClientError("AccessDenied", 403)

    logged_warnings: list[str] = []
    logged_exceptions: list[str] = []

    monkeypatch.setattr(
        "app.services.storage.s3.logger.warning",
        lambda msg, *args: logged_warnings.append(msg % args if args else msg),
    )
    monkeypatch.setattr(
        "app.core.exceptions.logger.exception",
        lambda msg, *args: logged_exceptions.append(msg % args if args else msg),
    )

    adapter = S3StorageAdapter(bucket_name="tenderlens-private", client=_FailingPutClient())
    with pytest.raises(RuntimeError, match="Object storage write failed"):
        adapter.save_file("companies/comp-1/tenders/doc-2.pdf", b"%PDF-1.4\ntest")
    assert any(
        "s3.operation_failed op=put_object error_code=AccessDenied http_status=403" in m
        for m in logged_warnings
    )

    mini_app = FastAPI()
    register_exception_handlers(mini_app)

    @mini_app.get("/boom")
    def boom() -> None:
        raise RuntimeError("super-secret-db-token-should-not-leak-to-client")

    with TestClient(mini_app, raise_server_exceptions=False) as client:
        res = client.get("/boom")
    assert res.status_code == 500
    body = res.json()["error"]
    assert body["code"] == "INTERNAL_SERVER_ERROR"
    assert "super-secret-db-token" not in res.text
    assert any(
        f"api.internal_server_error request_id={body['request_id']}" in m
        for m in logged_exceptions
    )


def test_normalize_s3_region_and_b2_client_initialization(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """S3StorageAdapter normalizes quoted/host-formatted B2 regions and passes s3v4 config."""
    import sys
    import types

    assert normalize_s3_region("us-east-005") == "us-east-005"
    assert normalize_s3_region(' "us-east-005" ') == "us-east-005"
    assert (
        normalize_s3_region("https://s3.us-east-005.backblazeb2.com")
        == "us-east-005"
    )
    assert (
        normalize_s3_region("", endpoint_url="https://s3.us-east-005.backblazeb2.com")
        == "us-east-005"
    )
    with pytest.raises(ValueError, match="Invalid S3_REGION"):
        normalize_s3_region("bad region with spaces")

    captured: dict[str, object] = {}

    class _FakeConfig:
        def __init__(self, **kwargs: object) -> None:
            self.kwargs = kwargs

    def _fake_boto3_client(service: str, **kwargs: object) -> object:
        captured["service"] = service
        captured["kwargs"] = kwargs
        return object()

    fake_boto3 = types.ModuleType("boto3")
    fake_boto3.client = _fake_boto3_client  # type: ignore[attr-defined]
    fake_botocore = types.ModuleType("botocore")
    fake_botocore_config = types.ModuleType("botocore.config")
    fake_botocore_config.Config = _FakeConfig  # type: ignore[attr-defined]

    monkeypatch.setitem(sys.modules, "boto3", fake_boto3)
    monkeypatch.setitem(sys.modules, "botocore", fake_botocore)
    monkeypatch.setitem(sys.modules, "botocore.config", fake_botocore_config)

    S3StorageAdapter(
        bucket_name='"tenderlens-ai-preview-docs"',
        endpoint_url='"https://s3.us-east-005.backblazeb2.com"',
        region_name='"us-east-005"',
        access_key_id='"key-id"',
        secret_access_key='"secret-key"',
    )

    assert captured["service"] == "s3"
    kwargs = captured["kwargs"]
    assert isinstance(kwargs, dict)
    assert kwargs["endpoint_url"] == "https://s3.us-east-005.backblazeb2.com"
    assert kwargs["region_name"] == "us-east-005"
    assert kwargs["aws_access_key_id"] == "key-id"
    assert kwargs["aws_secret_access_key"] == "secret-key"
    cfg = kwargs["config"]
    assert isinstance(cfg, _FakeConfig)
    assert cfg.kwargs["signature_version"] == "s3v4"
    assert cfg.kwargs["s3"] == {"addressing_style": "path"}
    assert cfg.kwargs["request_checksum_calculation"] == "when_required"
    assert cfg.kwargs["response_checksum_validation"] == "when_required"

    class _LegacyConfig:
        def __init__(self, *, signature_version: str, s3: dict[str, str]) -> None:
            self.signature_version = signature_version
            self.s3 = s3

    legacy_cfg = _build_s3_config(_LegacyConfig)
    assert isinstance(legacy_cfg, _LegacyConfig)
    assert legacy_cfg.signature_version == "s3v4"
    assert legacy_cfg.s3 == {"addressing_style": "path"}


def test_real_botocore_put_object_omits_checksum_headers_for_b2() -> None:
    """Real boto3/botocore S3StorageAdapter omits checksum/trailer headers B2 rejects."""
    import hashlib

    boto3 = pytest.importorskip("boto3")
    from botocore.config import Config
    from botocore.stub import Stubber

    payload = b"%PDF-1.4\nb2-compat"
    sha256_hex = hashlib.sha256(payload).hexdigest()
    key = "companies/comp-1/tenders/t1/doc-1.pdf"

    # 1. Confirm default boto3 >= 1.36 client emits x-amz-sdk-checksum-algorithm
    default_client = boto3.client(
        "s3",
        endpoint_url="https://s3.us-east-005.backblazeb2.com",
        region_name="us-east-005",
        aws_access_key_id="dummy-key",
        aws_secret_access_key="dummy-secret",
        config=Config(signature_version="s3v4", s3={"addressing_style": "path"}),
    )
    default_headers: list[str] = []

    class _StopWire(Exception):
        pass

    def _capture_default(request: Any, **kwargs: Any) -> None:
        default_headers.extend(str(k).lower() for k in request.headers.keys())
        raise _StopWire()

    default_client.meta.events.register("before-send.s3.PutObject", _capture_default)
    with pytest.raises(_StopWire):
        default_client.put_object(
            Bucket="tenderlens-ai-preview-docs",
            Key=key,
            Body=payload,
            ContentType="application/pdf",
            Metadata={"sha256": sha256_hex},
        )
    assert "x-amz-sdk-checksum-algorithm" in default_headers

    # 2. Confirm S3StorageAdapter omits checksum/trailer headers and uses path-style s3v4
    adapter = S3StorageAdapter(
        bucket_name="tenderlens-ai-preview-docs",
        endpoint_url="https://s3.us-east-005.backblazeb2.com",
        region_name="us-east-005",
        access_key_id="dummy-key",
        secret_access_key="dummy-secret",
    )
    fixed_url: list[str] = []
    fixed_headers: list[str] = []

    def _capture_fixed(request: Any, **kwargs: Any) -> None:
        fixed_url.append(str(request.url))
        fixed_headers.extend(str(k).lower() for k in request.headers.keys())
        raise _StopWire()

    adapter._client.meta.events.register("before-send.s3.PutObject", _capture_fixed)
    with pytest.raises(_StopWire):
        adapter._client.put_object(
            Bucket="tenderlens-ai-preview-docs",
            Key=key,
            Body=payload,
            ContentType="application/pdf",
            Metadata={"sha256": sha256_hex},
        )
    assert fixed_url == [
        f"https://s3.us-east-005.backblazeb2.com/tenderlens-ai-preview-docs/{key}"
    ]
    assert "x-amz-sdk-checksum-algorithm" not in fixed_headers
    assert "x-amz-trailer" not in fixed_headers
    assert "content-length" in fixed_headers
    assert "authorization" in fixed_headers

    # 3. Verify save_file() succeeds via botocore Stubber (head_object 404 -> put_object 200)
    stub_adapter = S3StorageAdapter(
        bucket_name="tenderlens-ai-preview-docs",
        endpoint_url="https://s3.us-east-005.backblazeb2.com",
        region_name="us-east-005",
        access_key_id="dummy-key",
        secret_access_key="dummy-secret",
    )
    stub = Stubber(stub_adapter._client)
    stub.add_client_error("head_object", service_error_code="404", http_status_code=404)
    stub.add_response(
        "put_object",
        {},
        {
            "Bucket": "tenderlens-ai-preview-docs",
            "Key": key,
            "Body": payload,
            "ContentType": "application/pdf",
            "Metadata": {"sha256": sha256_hex},
        },
    )
    with stub:
        meta = stub_adapter.save_file(key, payload)
    assert meta.storage_key == key
    assert meta.size_bytes == len(payload)
