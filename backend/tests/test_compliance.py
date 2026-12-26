"""Phase 8 tests: Deterministic candidate matching, BR-004 review rules, validity, and audit."""

import fitz
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.tender_requirement import TenderRequirement


def _register(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Compliance Reviewer",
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


def _pdf_with_text(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def _seed_requirement(
    db: Session,
    *,
    company_id: str,
    tender_id: str,
    category: str = "registration_legal",
    text: str = "Bidder must submit valid SECP registration certificate and NTN tax proof.",
) -> TenderRequirement:
    req = TenderRequirement(
        tender_id=tender_id,
        company_id=company_id,
        category=category,
        requirement_text=text,
        mandatory="true",
        page_no=1,
        source_pages=[1],
        source_quote="Valid SECP registration certificate required.",
        extraction_status="extracted",
        validation_status="validated",
        review_status="Confirmed",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


def test_matching_br004_review_audit_and_overview(
    client: TestClient, pg_session: Session, tmp_path, monkeypatch
) -> None:
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "UPLOAD_DIR", str(tmp_path))
    auth = _register(client, "comp@firm.pk", "Alpha Systems")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    company_id = auth["company_id"]

    # Upload company evidence PDF containing matching keywords
    upload = client.post(
        "/api/v1/company/documents",
        headers=headers,
        files={
            "file": (
                "secp_registration.pdf",
                _pdf_with_text("SECP incorporation registration certificate NTN verified."),
                "application/pdf",
            )
        },
        data={"document_type": "Registration", "issue_date": "2024-01-01"},
    )
    assert upload.status_code == 201
    doc_id = upload.json()["id"]

    # Create tender & seed requirement
    t_res = client.post(
        "/api/v1/tenders",
        headers=headers,
        json={"title": "PPRA IT Modernization", "authority": "PPRA", "jurisdiction": "Federal"},
    )
    assert t_res.status_code == 201
    tender_id = t_res.json()["id"]

    req = _seed_requirement(pg_session, company_id=company_id, tender_id=tender_id)
    req_id = str(req.id)

    # 1. Candidate suggestions are explainable and never auto-mark Matched
    cands = client.get(f"/api/v1/requirements/{req_id}/candidates", headers=headers)
    assert cands.status_code == 200
    cand_list = cands.json()
    assert len(cand_list) == 1
    assert cand_list[0]["company_document_id"] == doc_id
    assert "human review required" in cand_list[0]["notice"].lower()
    assert cand_list[0]["relevance_score"] > 0

    # 2. BR-004: Cannot mark Matched without linked evidence
    no_ev = client.put(
        f"/api/v1/requirements/{req_id}/compliance",
        headers=headers,
        json={"status": "Matched", "reviewer_notes": "Looks good"},
    )
    assert no_ev.status_code == 422
    assert no_ev.json()["error"]["code"] == "EVIDENCE_REQUIRED_FOR_MATCH"

    # 3. Attach evidence
    attach = client.post(
        f"/api/v1/requirements/{req_id}/evidence",
        headers=headers,
        json={"company_document_id": doc_id, "rationale": "SECP cert matches clause"},
    )
    assert attach.status_code == 201
    link_id = attach.json()["id"]

    # 4. BR-004: Cannot mark Matched without reviewer_notes
    no_notes = client.put(
        f"/api/v1/requirements/{req_id}/compliance",
        headers=headers,
        json={"status": "Matched"},
    )
    assert no_notes.status_code == 422
    assert no_notes.json()["error"]["code"] == "REVIEWER_NOTES_REQUIRED"

    # 5. Mark Matched with linked evidence and notes
    matched = client.put(
        f"/api/v1/requirements/{req_id}/compliance",
        headers=headers,
        json={
            "status": "Matched",
            "reviewer_notes": "Verified active SECP registration certificate on page 1.",
        },
    )
    assert matched.status_code == 200
    assert matched.json()["status"] == "Matched"

    # 6. Overview reflects Matched & non-legal disclaimer
    overview = client.get(f"/api/v1/tenders/{tender_id}/compliance", headers=headers)
    assert overview.status_code == 200
    ov = overview.json()
    assert ov["total_requirements"] == 1
    assert ov["matched_count"] == 1
    assert "does not represent official" in ov["advisory_disclaimer"].lower()

    # 7. Removing only evidence downgrades Matched -> Needs Verification & logs audit
    rem = client.delete(f"/api/v1/requirements/{req_id}/evidence/{link_id}", headers=headers)
    assert rem.status_code == 204

    audit = client.get(f"/api/v1/requirements/{req_id}/audit-history", headers=headers)
    assert audit.status_code == 200
    entries = audit.json()
    assert len(entries) == 3
    assert entries[0]["previous_status"] == "Matched"
    assert entries[0]["new_status"] == "Needs Verification"


def test_gap_validation_document_validity_and_tenant_isolation(
    client: TestClient, pg_session: Session, tmp_path, monkeypatch
) -> None:
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "UPLOAD_DIR", str(tmp_path))
    auth_a = _register(client, "a@comp.pk", "Company A")
    auth_b = _register(client, "b@comp.pk", "Company B")
    h_a = {"Authorization": f"Bearer {auth_a['access_token']}"}
    h_b = {"Authorization": f"Bearer {auth_b['access_token']}"}

    comp_a_id = auth_a["company_id"]

    up = client.post(
        "/api/v1/company/documents",
        headers=h_a,
        files={
            "file": (
                "tax_cert.pdf",
                _pdf_with_text("FBR NTN tax registration certificate for bidder."),
                "application/pdf",
            )
        },
        data={"document_type": "Tax Filing", "issue_date": "2024-06-01"},
    )
    assert up.status_code == 201
    doc_id = up.json()["id"]

    # Invalid expiry < issue_date rejected
    bad_val = client.patch(
        f"/api/v1/company/documents/{doc_id}/validity",
        headers=h_a,
        json={"expiry_date": "2023-01-01"},
    )
    assert bad_val.status_code == 422

    # Valid expired date + reviewer confirmation sets expiry_date_source=reviewer_verified
    ok_val = client.patch(
        f"/api/v1/company/documents/{doc_id}/validity",
        headers=h_a,
        json={
            "expiry_date": "2024-12-31",
            "issuing_authority": "FBR",
            "document_reference_no": "NTN-9988",
            "confirm_expiry_verified": True,
            "status": "Reviewed",
        },
    )
    assert ok_val.status_code == 200
    assert ok_val.json()["expiry_date_source"] == "reviewer_verified"
    assert ok_val.json()["issuing_authority"] == "FBR"

    t_res = client.post(
        "/api/v1/tenders",
        headers=h_a,
        json={"title": "KPPRA Portal", "authority": "KPPRA", "jurisdiction": "KP"},
    )
    tender_id = t_res.json()["id"]
    req = _seed_requirement(pg_session, company_id=comp_a_id, tender_id=tender_id)
    req_id = str(req.id)

    # Candidate flags expired warning
    cands = client.get(f"/api/v1/requirements/{req_id}/candidates", headers=h_a).json()
    assert cands[0]["expiry_warning"] is not None

    # Gap Identified requires gap_reason or reviewer_notes
    bad_gap = client.put(
        f"/api/v1/requirements/{req_id}/compliance",
        headers=h_a,
        json={"status": "Gap Identified"},
    )
    assert bad_gap.status_code == 422

    ok_gap = client.put(
        f"/api/v1/requirements/{req_id}/compliance",
        headers=h_a,
        json={"status": "Gap Identified", "gap_reason": "Tax certificate expired."},
    )
    assert ok_gap.status_code == 200

    # Cross-tenant isolation: Company B denied (404) on all Company A endpoints
    assert client.get(f"/api/v1/tenders/{tender_id}/compliance", headers=h_b).status_code == 404
    assert client.get(f"/api/v1/requirements/{req_id}/candidates", headers=h_b).status_code == 404
    assert (
        client.get(f"/api/v1/requirements/{req_id}/audit-history", headers=h_b).status_code == 404
    )
    assert (
        client.put(
            f"/api/v1/requirements/{req_id}/compliance",
            headers=h_b,
            json={"status": "Needs Verification"},
        ).status_code
        == 404
    )
