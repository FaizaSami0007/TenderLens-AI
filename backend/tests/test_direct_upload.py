"""Phase 3D tests: Direct-to-S3/B2 presigned upload, idempotency, orphan cleanup, and quota."""

from io import BytesIO
from typing import Any

import fitz
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.services.documents.document_service import (
    complete_company_direct_upload,
    complete_tender_direct_upload,
    init_company_direct_upload,
    init_tender_direct_upload,
)
from app.services.storage.s3 import S3StorageAdapter


class _NotFoundError(Exception):
    def __init__(self) -> None:
        super().__init__("Not found")
        self.response = {
            "Error": {"Code": "NoSuchKey"},
            "ResponseMetadata": {"HTTPStatusCode": 404},
        }


class _FakeS3Client:
    def __init__(self) -> None:
        self.objects: dict[tuple[str, str], bytes] = {}

    def put_object(self, **kwargs: Any) -> dict[str, Any]:
        self.objects[(kwargs["Bucket"], kwargs["Key"])] = kwargs["Body"]
        return {}

    def get_object(self, **kwargs: Any) -> dict[str, Any]:
        raw = self.objects.get((kwargs["Bucket"], kwargs["Key"]))
        if raw is None:
            raise _NotFoundError()
        return {"Body": BytesIO(raw)}

    def head_object(self, **kwargs: Any) -> dict[str, Any]:
        if (kwargs["Bucket"], kwargs["Key"]) not in self.objects:
            raise _NotFoundError()
        return {"ContentLength": len(self.objects[(kwargs["Bucket"], kwargs["Key"])])}

    def delete_object(self, **kwargs: Any) -> dict[str, Any]:
        self.objects.pop((kwargs["Bucket"], kwargs["Key"]), None)
        return {}

    def generate_presigned_url(
        self, operation: str, *, Params: dict[str, Any], ExpiresIn: int
    ) -> str:
        return (
            f"https://s3.us-west-004.backblazeb2.com/{Params['Bucket']}/{Params['Key']}"
            f"?op={operation}&expires={ExpiresIn}"
        )


def _sample_pdf(text: str = "Valid tender compliance PDF content.") -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    raw = doc.tobytes()
    doc.close()
    return raw


def _register_and_login(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Direct Upload Tester",
            "email": email,
            "password": "Password123",
            "company_name": company,
        },
    )
    assert res.status_code == 201
    login = client.post("/api/v1/auth/login", json={"email": email, "password": "Password123"})
    assert login.status_code == 200
    return login.json()


def test_direct_company_and_tender_upload_lifecycle_and_idempotency(
    client: TestClient, pg_session: Session
) -> None:
    """Authorize presigned PUT, upload to fake B2, complete idempotently, and enforce scope."""
    auth_a = _register_and_login(client, "du_a@comp.pk", "Direct Co A")
    auth_b = _register_and_login(client, "du_b@comp.pk", "Direct Co B")
    h_a = {"Authorization": f"Bearer {auth_a['access_token']}"}

    fake = _FakeS3Client()
    s3 = S3StorageAdapter(bucket_name="tenderlens-free-b2", client=fake)

    # 1. Company document direct upload
    pdf_bytes = _sample_pdf(
        "SECP registration certificate and NTN tax proof for Direct Co A compliance evidence."
    )
    key, url, expires = init_company_direct_upload(
        pg_session,
        company_id=auth_a["company_id"],
        raw_filename="secp.pdf",
        content_type="application/pdf",
        file_size_bytes=len(pdf_bytes),
        storage=s3,
    )
    assert key.startswith(f"companies/{auth_a['company_id']}/evidence/")
    assert "backblazeb2.com" in url
    assert expires == 300

    # Simulate browser PUT directly to B2
    fake.put_object(Bucket="tenderlens-free-b2", Key=key, Body=pdf_bytes)

    doc1 = complete_company_direct_upload(
        pg_session,
        company_id=auth_a["company_id"],
        user_id=auth_a["user_id"],
        storage_key=key,
        raw_filename="secp.pdf",
        declared_content_type="application/pdf",
        document_type="Registration",
        storage=s3,
    )
    # Idempotent retry returns same record
    doc2 = complete_company_direct_upload(
        pg_session,
        company_id=auth_a["company_id"],
        user_id=auth_a["user_id"],
        storage_key=key,
        raw_filename="secp.pdf",
        declared_content_type="application/pdf",
        document_type="Registration",
        storage=s3,
    )
    assert doc1.id == doc2.id
    assert doc1.extracted_page_count == 1

    # Cross-tenant key spoofing is rejected
    from app.core.exceptions import AppError

    with pytest.raises(AppError) as exc_info:
        complete_company_direct_upload(
            pg_session,
            company_id=auth_b["company_id"],
            user_id=auth_b["user_id"],
            storage_key=key,
            raw_filename="secp.pdf",
            declared_content_type="application/pdf",
            document_type="Registration",
            storage=s3,
        )
    assert exc_info.value.status_code == 403

    # 2. Tender document direct upload + invalid PDF orphan cleanup
    t_res = client.post(
        "/api/v1/tenders",
        headers=h_a,
        json={
            "title": "Direct Upload RFP",
            "authority": "KPPRA",
            "jurisdiction": "Khyber Pakhtunkhwa",
        },
    )
    assert t_res.status_code == 201
    tender_id = t_res.json()["id"]

    t_key, _, _ = init_tender_direct_upload(
        pg_session,
        company_id=auth_a["company_id"],
        tender_id=tender_id,
        raw_filename="bad.pdf",
        content_type="application/pdf",
        file_size_bytes=20,
        storage=s3,
    )
    fake.put_object(Bucket="tenderlens-free-b2", Key=t_key, Body=b"NOT_A_PDF_PAYLOAD")
    with pytest.raises(AppError):
        complete_tender_direct_upload(
            pg_session,
            company_id=auth_a["company_id"],
            tender_id=tender_id,
            user_id=auth_a["user_id"],
            storage_key=t_key,
            raw_filename="bad.pdf",
            declared_content_type="application/pdf",
            storage=s3,
        )
    # Orphaned invalid object must be deleted from B2
    assert s3.exists(t_key) is False


def test_free_tier_storage_quota_blocks_excess_upload(
    client: TestClient, pg_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Application-level MAX_TOTAL_STORAGE_MB quota prevents exceeding $0 free storage."""
    monkeypatch.setattr(get_settings(), "MAX_TOTAL_STORAGE_MB", 1)
    auth = _register_and_login(client, "quota@comp.pk", "Quota Co")
    fake = _FakeS3Client()
    s3 = S3StorageAdapter(bucket_name="tenderlens-free-b2", client=fake)

    from app.core.exceptions import AppError

    with pytest.raises(AppError) as exc_info:
        init_company_direct_upload(
            pg_session,
            company_id=auth["company_id"],
            raw_filename="too_big_for_quota.pdf",
            content_type="application/pdf",
            file_size_bytes=2 * 1024 * 1024,
            storage=s3,
        )
    assert exc_info.value.status_code == 413
    assert exc_info.value.code == "STORAGE_QUOTA_EXCEEDED"
