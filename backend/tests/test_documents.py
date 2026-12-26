"""Phase 6 tests: upload validation, storage, PyMuPDF extraction & tenant isolation."""

import uuid
from pathlib import Path

import fitz
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.tender import Tender
from app.services.storage.local import LocalStorageAdapter


def _build_pdf(pages: list[str], *, image_only_pages: set[int] | None = None) -> bytes:
    """Create a synthetic in-memory PDF using PyMuPDF."""
    doc = fitz.open()
    for idx, text in enumerate(pages):
        page = doc.new_page()
        if image_only_pages and idx in image_only_pages:
            # Draw a rectangle to simulate scanned/graphical content without digital text
            page.draw_rect(fitz.Rect(50, 50, 200, 200), color=(0, 0, 0), fill=(0.8, 0.8, 0.8))
        elif text:
            page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def _register(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": email,
            "password": "Password123",
            "company_name": company,
        },
    )
    assert res.status_code == 201
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123"},
    )
    assert login_res.status_code == 200
    return login_res.json()


@pytest.fixture()
def isolated_upload_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Isolate UPLOAD_DIR per test so no files persist in repo storage."""
    monkeypatch.setattr(get_settings(), "UPLOAD_DIR", str(tmp_path))
    return tmp_path


def test_local_storage_prevents_path_traversal_and_deletes_cleanly(tmp_path: Path) -> None:
    store = LocalStorageAdapter(tmp_path)
    store.save_file("companies/c1/evidence/doc.pdf", b"%PDF-1.4 test")
    assert store.exists("companies/c1/evidence/doc.pdf")
    assert store.read_file("companies/c1/evidence/doc.pdf") == b"%PDF-1.4 test"

    with pytest.raises(ValueError):
        store.save_file("../../evil.pdf", b"bad")

    store.delete_file("companies/c1/evidence/doc.pdf")
    assert not store.exists("companies/c1/evidence/doc.pdf")


def test_upload_validation_rejects_invalid_pdfs(
    client: TestClient, isolated_upload_dir: Path
) -> None:
    auth = _register(client, "val@co.pk", "Val Co")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    # Non-PDF extension
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert res.status_code == 415

    # Fake PDF extension with non-PDF magic bytes
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("fake.pdf", b"NOT_A_PDF_HEADER", "application/pdf")},
    )
    assert res.status_code == 415

    # Empty file
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )
    assert res.status_code == 400

    # Corrupt PDF with valid magic header
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("corrupt.pdf", b"%PDF-1.4 broken-body", "application/pdf")},
    )
    assert res.status_code == 400

    # Path traversal filename
    valid_pdf = _build_pdf(["Valid page text with enough characters for extraction check."])
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("../../etc/passwd.pdf", valid_pdf, "application/pdf")},
    )
    assert res.status_code == 400


def test_upload_oversized_pdf_rejected(
    client: TestClient, isolated_upload_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(get_settings(), "MAX_UPLOAD_MB", 1)
    auth = _register(client, "big@co.pk", "Big Co")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    oversized = b"%PDF-1.4\n" + (b"0" * (1024 * 1024 + 100))
    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("big.pdf", oversized, "application/pdf")},
    )
    assert res.status_code == 413


def test_mixed_pdf_extraction_preserves_page_numbers_and_reprocess_is_idempotent(
    client: TestClient, isolated_upload_dir: Path
) -> None:
    auth = _register(client, "ext@co.pk", "Extract Co")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    pdf_bytes = _build_pdf(
        [
            "Page one contains clear digital registration details for Extract Co.",
            "",
            "Page three contains clear tax compliance certificate details and numbers.",
        ],
        image_only_pages={1},
    )

    res = client.post(
        "/api/v1/company/documents",
        headers=headers,
        data={"document_type": "Registration"},
        files={"file": ("cert.pdf", pdf_bytes, "application/pdf")},
    )
    assert res.status_code == 201
    body = res.json()
    assert body["page_count"] == 3
    assert body["extracted_page_count"] == 2
    assert body["ocr_required_page_count"] == 1
    assert body["processing_status"] == "completed_with_warnings"
    assert body["status"] == "Extracted"
    assert "storage_key" not in body

    doc_id = body["id"]
    pages_res = client.get(f"/api/v1/company/documents/{doc_id}/pages", headers=headers)
    assert pages_res.status_code == 200
    pages = pages_res.json()
    assert [p["page_no"] for p in pages] == [1, 2, 3]
    assert pages[0]["extraction_status"] == "extracted"
    assert pages[1]["extraction_status"] == "ocr_required"
    assert pages[2]["extraction_status"] == "extracted"

    # Reprocess does not duplicate pages
    rep = client.post(f"/api/v1/company/documents/{doc_id}/reprocess", headers=headers)
    assert rep.status_code == 200
    pages_after = client.get(f"/api/v1/company/documents/{doc_id}/pages", headers=headers).json()
    assert [p["page_no"] for p in pages_after] == [1, 2, 3]

    # Duplicate upload in same company returns 409
    dup = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={"file": ("cert_copy.pdf", pdf_bytes, "application/pdf")},
    )
    assert dup.status_code == 409


def test_cross_tenant_document_isolation_and_delete(
    client: TestClient, isolated_upload_dir: Path
) -> None:
    a = _register(client, "a@compa.pk", "Company A")
    b = _register(client, "b@compb.pk", "Company B")
    headers_a = {"Authorization": f"Bearer {a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {b['access_token']}"}

    pdf_bytes = _build_pdf(["Confidential Company A registration document text content."])
    up_a = client.post(
        "/api/v1/company/documents",
        headers=headers_a,
        files={"file": ("secp.pdf", pdf_bytes, "application/pdf")},
    )
    assert up_a.status_code == 201
    doc_id = up_a.json()["id"]

    # Company B CAN upload an identical checksum to its own library (company-scoped duplicate rule)
    up_b = client.post(
        "/api/v1/company/documents",
        headers=headers_b,
        files={"file": ("secp.pdf", pdf_bytes, "application/pdf")},
    )
    assert up_b.status_code == 201

    # Company B CANNOT read metadata, pages, or delete Company A's document
    assert client.get(f"/api/v1/company/documents/{doc_id}", headers=headers_b).status_code == 404
    assert (
        client.get(f"/api/v1/company/documents/{doc_id}/pages", headers=headers_b).status_code
        == 404
    )
    assert (
        client.delete(f"/api/v1/company/documents/{doc_id}", headers=headers_b).status_code == 404
    )

    # Company A can delete its own document; deleted doc cannot be reprocessed
    assert (
        client.delete(f"/api/v1/company/documents/{doc_id}", headers=headers_a).status_code == 204
    )
    assert (
        client.post(f"/api/v1/company/documents/{doc_id}/reprocess", headers=headers_a).status_code
        == 404
    )


def test_tender_document_upload_and_tenant_scoping(
    client: TestClient, pg_session: Session, isolated_upload_dir: Path
) -> None:
    a = _register(client, "ta@compa.pk", "Tender Co A")
    b = _register(client, "tb@compb.pk", "Tender Co B")
    headers_a = {"Authorization": f"Bearer {a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {b['access_token']}"}

    tender = Tender(
        company_id=uuid.UUID(a["company_id"]),
        title="KPITB Cloud RFP",
        authority="KPPRA",
        jurisdiction="Khyber Pakhtunkhwa",
        created_by=uuid.UUID(a["user_id"]),
    )
    pg_session.add(tender)
    pg_session.commit()
    pg_session.refresh(tender)

    pdf_bytes = _build_pdf(["Tender Section 1: Bidders must submit technical and financial bids."])

    # Company B cannot attach document to Company A's tender
    denied = client.post(
        f"/api/v1/tenders/{tender.id}/documents",
        headers=headers_b,
        files={"file": ("rfp.pdf", pdf_bytes, "application/pdf")},
    )
    assert denied.status_code == 404

    # Company A can upload, list, inspect pages, and delete
    ok = client.post(
        f"/api/v1/tenders/{tender.id}/documents",
        headers=headers_a,
        files={"file": ("rfp.pdf", pdf_bytes, "application/pdf")},
    )
    assert ok.status_code == 201
    tdoc_id = ok.json()["id"]
    assert ok.json()["page_count"] == 1

    pages = client.get(
        f"/api/v1/tenders/{tender.id}/documents/{tdoc_id}/pages", headers=headers_a
    )
    assert pages.status_code == 200
    assert pages.json()[0]["page_no"] == 1
    assert pages.json()[0]["ocr_used"] is False
    assert pages.json()[0]["ocr_status"] == "not_required"
