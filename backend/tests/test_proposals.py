"""Phase 10 tests: Proposal workspace, deterministic drafting, matrix, versioning, and DOCX."""

import io
import xml.etree.ElementTree as ET
import zipfile

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.compliance_result import ComplianceResult
from app.models.tender_requirement import TenderRequirement


def _register(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Proposal Manager",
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


def test_proposal_lifecycle_deterministic_drafting_versioning_and_docx(
    client: TestClient, pg_session: Session
) -> None:
    auth_a = _register(client, "prop_a@comp.pk", "Proposal Co A")
    auth_b = _register(client, "prop_b@comp.pk", "Proposal Co B")
    h_a = {"Authorization": f"Bearer {auth_a['access_token']}"}
    h_b = {"Authorization": f"Bearer {auth_b['access_token']}"}

    # Add verified company project
    proj = client.post(
        "/api/v1/company/projects",
        headers=h_a,
        json={
            "title": "KP E-Procurement Portal",
            "client": "KPITB",
            "currency": "PKR",
            "value_amount": "15000000.00",
            "description": "Delivered web-based procurement workflow.",
        },
    )
    assert proj.status_code == 201

    # Create tender & seed a requirement with Needs Verification compliance
    t = client.post(
        "/api/v1/tenders",
        headers=h_a,
        json={"title": "PPRA Bid System", "authority": "PPRA", "jurisdiction": "Federal"},
    ).json()
    tender_id = t["id"]

    req = TenderRequirement(
        tender_id=tender_id,
        company_id=auth_a["company_id"],
        category="technical",
        requirement_text="System must support role-based access control.",
        mandatory="true",
        page_no=3,
        extraction_status="extracted",
        validation_status="validated",
        review_status="Confirmed",
    )
    pg_session.add(req)
    pg_session.commit()
    pg_session.refresh(req)

    comp = ComplianceResult(
        requirement_id=req.id,
        company_id=auth_a["company_id"],
        status="Needs Verification",
        verification_reason="Awaiting architecture confirmation.",
    )
    pg_session.add(comp)
    pg_session.commit()

    # 1. Initialize proposal workspace
    init = client.post(f"/api/v1/tenders/{tender_id}/proposal", headers=h_a)
    assert init.status_code == 200
    ws = init.json()
    assert len(ws["sections"]) == 13
    assert len(ws["versions"]) == 1
    assert "does not certify legal eligibility" in ws["advisory_disclaimer"].lower()

    exp_sec = next(s for s in ws["sections"] if s["section_key"] == "company_experience")
    assert "KP E-Procurement Portal" in exp_sec["content"]

    cov_sec = next(s for s in ws["sections"] if s["section_key"] == "cover_page")
    assert "required information not provided" in cov_sec["content"]

    # 2. Cannot mark incomplete section Reviewed (422)
    bad_rev = client.patch(
        f"/api/v1/tenders/{tender_id}/proposal/sections/cover_page",
        headers=h_a,
        json={"state": "Reviewed", "expected_edit_version": cov_sec["edit_version"]},
    )
    assert bad_rev.status_code == 422

    # 3. Edit section cleanly & mark Reviewed
    ok_edit = client.patch(
        f"/api/v1/tenders/{tender_id}/proposal/sections/cover_page",
        headers=h_a,
        json={
            "content": "PROPOSAL SUBMISSION DRAFT\nTender: PPRA Bid System\nCompany: Proposal Co A",
            "state": "Reviewed",
            "expected_edit_version": cov_sec["edit_version"],
        },
    )
    assert ok_edit.status_code == 200
    assert ok_edit.json()["state"] == "Reviewed"
    new_ver = ok_edit.json()["edit_version"]

    # 4. Optimistic concurrency conflict (409)
    conflict = client.patch(
        f"/api/v1/tenders/{tender_id}/proposal/sections/cover_page",
        headers=h_a,
        json={"content": "Stale overwrite", "expected_edit_version": cov_sec["edit_version"]},
    )
    assert conflict.status_code == 409

    # 5. Compliance response matrix updates without mutating Phase 8 ComplianceResult
    mx_resp = client.put(
        f"/api/v1/tenders/{tender_id}/proposal/compliance-matrix/{req.id}",
        headers=h_a,
        json={
            "response_text": "RBAC is supported; verification evidence pending.",
            "review_state": "Draft",
        },
    )
    assert mx_resp.status_code == 200
    pg_session.refresh(comp)
    assert comp.status == "Needs Verification"

    # 6. Create immutable v2 snapshot, then restore v1 (creates v3 without deleting v1 or v2)
    v2 = client.post(
        f"/api/v1/tenders/{tender_id}/proposal/versions",
        headers=h_a,
        json={"version_note": "Cover page reviewed"},
    )
    assert v2.status_code == 201
    assert v2.json()["version"] == 2

    v1_id = ws["versions"][0]["id"]
    restored = client.post(
        f"/api/v1/tenders/{tender_id}/proposal/versions/{v1_id}/restore",
        headers=h_a,
    )
    assert restored.status_code == 200
    assert restored.json()["version"] == 3
    assert "Restored from version v1" in restored.json()["version_note"]

    versions_list = client.get(f"/api/v1/tenders/{tender_id}/proposal/versions", headers=h_a).json()
    assert len(versions_list) == 3

    # 7. Export private DOCX & validate ZIP + XML structure
    exp = client.get(f"/api/v1/tenders/{tender_id}/proposal/export", headers=h_a)
    assert exp.status_code == 200
    assert "wordprocessingml.document" in exp.headers["content-type"]

    with zipfile.ZipFile(io.BytesIO(exp.content), "r") as zf:
        assert zf.testzip() is None
        doc_xml = zf.read("word/document.xml")
        root = ET.fromstring(doc_xml)
        full_text = "".join(root.itertext())
        assert "PPRA Bid System" in full_text
        assert "KP E-Procurement Portal" in full_text
        assert "required information not provided" in full_text

    # 8. Cross-company isolation (404)
    assert client.get(f"/api/v1/tenders/{tender_id}/proposal", headers=h_b).status_code == 404
    assert (
        client.get(f"/api/v1/tenders/{tender_id}/proposal/export", headers=h_b).status_code == 404
    )
    assert (
        client.post(
            f"/api/v1/tenders/{tender_id}/proposal/versions/{v1_id}/restore",
            headers=h_b,
        ).status_code
        == 404
    )
    assert new_ver > cov_sec["edit_version"]
