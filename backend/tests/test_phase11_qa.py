"""Phase 11 QA: Integrated E2E, IDOR/security, input-handling, DOCX OOXML, and latency checks."""

import io
import time
import xml.etree.ElementTree as ET
import zipfile

import fitz
from fastapi.testclient import TestClient


def _register(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "QA Lead",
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


def _pdf(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def test_phase11_integrated_e2e_security_docx_and_latency(
    client: TestClient, tmp_path, monkeypatch
) -> None:
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "UPLOAD_DIR", str(tmp_path))

    # 1. Auth & company setup (Workflow A)
    auth_a = _register(client, "qa_lead@alpha.pk", "Alpha QA Systems")
    auth_b = _register(client, "qa_lead@beta.pk", "Beta Rival Ltd")
    h_a = {"Authorization": f"Bearer {auth_a['access_token']}"}
    h_b = {"Authorization": f"Bearer {auth_b['access_token']}"}

    prof = client.put(
        "/api/v1/company/profile",
        headers=h_a,
        json={
            "name": "Alpha QA Systems",
            "registration_no": "SECP-001122",
            "tax_no": "NTN-778899",
            "address": "Islamabad, Pakistan",
            "contact_email": "info@alpha.pk",
            "industry": "Software Engineering",
            "services": "Cloud & ERP Delivery",
            "team_summary": "15 senior engineers",
        },
    )
    assert prof.status_code == 200

    # 2. Company document & project (Workflow B)
    doc_res = client.post(
        "/api/v1/company/documents",
        headers=h_a,
        files={
            "file": (
                "secp.pdf",
                _pdf("SECP incorporation certificate SECP-001122 issued to Alpha QA Systems."),
                "application/pdf",
            )
        },
        data={"document_type": "Registration", "issue_date": "2024-01-01"},
    )
    assert doc_res.status_code == 201
    comp_doc_id = doc_res.json()["id"]

    # 3. Tender creation & document upload (Workflow C)
    t_res = client.post(
        "/api/v1/tenders",
        headers=h_a,
        json={
            "title": "PPRA Cloud ERP Tender",
            "reference_no": "PPRA-2026-99",
            "authority": "PPRA",
            "jurisdiction": "Federal",
        },
    )
    assert t_res.status_code == 201
    tender_id = t_res.json()["id"]

    td_res = client.post(
        f"/api/v1/tenders/{tender_id}/documents",
        headers=h_a,
        files={
            "file": (
                "rfp.pdf",
                _pdf("Bidders must submit bid security of PKR 500,000 and SECP registration."),
                "application/pdf",
            )
        },
    )
    assert td_res.status_code == 201

    # 4. Retrieval & Assistant (Workflow F)
    t0 = time.perf_counter()
    ret = client.get(
        f"/api/v1/tenders/{tender_id}/retrieve",
        headers=h_a,
        params={"q": "bid security"},
    )
    retrieve_ms = (time.perf_counter() - t0) * 1000
    assert ret.status_code == 200
    assert len(ret.json()["passages"]) >= 1

    conv = client.post(
        f"/api/v1/tenders/{tender_id}/conversations", headers=h_a, json={}
    ).json()
    ask = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        headers=h_a,
        json={"question": "What is the bid security?"},
    )
    assert ask.status_code == 201
    assert ask.json()["assistant_message"]["uncertainty_state"] == "provider_unavailable"

    # 5. Proposal init, XSS/SQLi/Unicode XML escaping, and DOCX validation (Workflow G)
    t1 = time.perf_counter()
    ws = client.post(f"/api/v1/tenders/{tender_id}/proposal", headers=h_a)
    init_ms = (time.perf_counter() - t1) * 1000
    assert ws.status_code == 200
    cov = next(s for s in ws.json()["sections"] if s["section_key"] == "cover_page")

    unsafe_payload = (
        "Proposal & Co <script>alert(1)</script> '; DROP TABLE users; -- "
        "Unicode: ٹینڈر لینز — ✓"
    )
    upd = client.patch(
        f"/api/v1/tenders/{tender_id}/proposal/sections/cover_page",
        headers=h_a,
        json={"content": unsafe_payload, "expected_edit_version": cov["edit_version"]},
    )
    assert upd.status_code == 200

    t2 = time.perf_counter()
    exp = client.get(f"/api/v1/tenders/{tender_id}/proposal/export", headers=h_a)
    export_ms = (time.perf_counter() - t2) * 1000
    assert exp.status_code == 200

    with zipfile.ZipFile(io.BytesIO(exp.content), "r") as zf:
        assert zf.testzip() is None
        assert set(zf.namelist()) >= {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
        raw_xml = zf.read("word/document.xml").decode("utf-8")
        assert "<script>" not in raw_xml
        assert "&lt;script&gt;" in raw_xml
        root = ET.fromstring(raw_xml)
        text_out = "".join(root.itertext())
        assert "Unicode: ٹینڈر لینز" in text_out

    # 6. Cross-company IDOR matrix (Company B denied across all resources)
    assert (
        client.get(f"/api/v1/company/{auth_a['company_id']}/profile", headers=h_b).status_code
        == 403
    )
    assert client.get(f"/api/v1/company/documents/{comp_doc_id}", headers=h_b).status_code == 404
    assert client.get(f"/api/v1/tenders/{tender_id}", headers=h_b).status_code == 404
    assert client.get(f"/api/v1/tenders/{tender_id}/compliance", headers=h_b).status_code == 404
    assert client.get(f"/api/v1/tenders/{tender_id}/conversations", headers=h_b).status_code == 404
    assert client.get(f"/api/v1/tenders/{tender_id}/proposal", headers=h_b).status_code == 404
    assert (
        client.get(f"/api/v1/tenders/{tender_id}/proposal/export", headers=h_b).status_code == 404
    )

    # 7. Invalid UUID & malformed JSON handling
    assert client.get("/api/v1/tenders/not-a-uuid", headers=h_a).status_code == 422
    assert (
        client.post(
            "/api/v1/tenders",
            headers={**h_a, "Content-Type": "application/json"},
            content=b"{malformed",
        ).status_code
        == 422
    )

    # 8. Logout & token revocation check
    logout = client.post("/api/v1/auth/logout", headers=h_a)
    assert logout.status_code == 200
    assert client.get("/api/v1/auth/me", headers=h_a).status_code == 401

    # Bounded sanity latency check (local TestClient)
    assert retrieve_ms < 5000
    assert init_ms < 5000
    assert export_ms < 5000
    print(
        f"PHASE11_LATENCY_MS retrieve={retrieve_ms:.1f} "
        f"proposal_init={init_ms:.1f} docx_export={export_ms:.1f}"
    )
