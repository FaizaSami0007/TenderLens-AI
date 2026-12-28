"""Phase 7 tests: Tender Workspace CRUD, lifecycle rules, and tenant isolation."""

import fitz
from fastapi.testclient import TestClient


def _register(client: TestClient, email: str, company: str) -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Tender Owner",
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


def _sample_pdf() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Sample tender text with sufficient length for extraction.")
    data = doc.tobytes()
    doc.close()
    return data


def test_tender_crud_search_archive_and_dependency_delete_guard(
    client: TestClient, tmp_path, monkeypatch
) -> None:
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "UPLOAD_DIR", str(tmp_path))
    auth = _register(client, "crud@comp.pk", "CRUD Co")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    # Invalid payload rejected
    bad = client.post("/api/v1/tenders", headers=headers, json={"title": "A"})
    assert bad.status_code == 422

    # Create 2 tenders
    t1 = client.post(
        "/api/v1/tenders",
        headers=headers,
        json={
            "title": "KPITB Cloud RFP",
            "reference_no": "KP-01",
            "authority": "KPPRA",
            "jurisdiction": "Khyber Pakhtunkhwa",
        },
    )
    assert t1.status_code == 201
    t1_id = t1.json()["id"]

    t2 = client.post(
        "/api/v1/tenders",
        headers=headers,
        json={
            "title": "NADRA Portal Dev",
            "reference_no": "ND-02",
            "authority": "Federal PPRA",
            "jurisdiction": "Federal",
        },
    )
    assert t2.status_code == 201
    t2_id = t2.json()["id"]

    # Search & filter
    search = client.get("/api/v1/tenders?q=KPITB", headers=headers)
    assert search.status_code == 200
    assert search.json()["total"] == 1
    assert search.json()["items"][0]["id"] == t1_id

    # Update permitted fields
    upd = client.patch(
        f"/api/v1/tenders/{t1_id}",
        headers=headers,
        json={"description": "Updated scope notes"},
    )
    assert upd.status_code == 200
    assert upd.json()["description"] == "Updated scope notes"

    # Upload doc to t1 -> delete must be blocked (409), archive succeeds
    up = client.post(
        f"/api/v1/tenders/{t1_id}/documents",
        headers=headers,
        files={"file": ("rfp.pdf", _sample_pdf(), "application/pdf")},
    )
    assert up.status_code == 201

    del_blocked = client.delete(f"/api/v1/tenders/{t1_id}", headers=headers)
    assert del_blocked.status_code == 409

    arch = client.post(f"/api/v1/tenders/{t1_id}/archive", headers=headers)
    assert arch.status_code == 200
    assert arch.json()["is_archived"] is True
    assert arch.json()["status"] == "Archived"

    # Draft t2 with no docs can be deleted cleanly
    assert client.delete(f"/api/v1/tenders/{t2_id}", headers=headers).status_code == 204


def test_cross_company_tender_isolation(client: TestClient) -> None:
    a = _register(client, "tenda@compa.pk", "Tender A")
    b = _register(client, "tendb@compb.pk", "Tender B")
    headers_a = {"Authorization": f"Bearer {a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {b['access_token']}"}

    t = client.post(
        "/api/v1/tenders",
        headers=headers_a,
        json={
            "title": "Private Tender A",
            "authority": "KPPRA",
            "jurisdiction": "KP",
        },
    ).json()
    tid = t["id"]

    assert client.get("/api/v1/tenders", headers=headers_b).json()["total"] == 0
    assert client.get(f"/api/v1/tenders/{tid}", headers=headers_b).status_code == 404
    assert (
        client.patch(f"/api/v1/tenders/{tid}", headers=headers_b, json={"title": "Hacked"})
        .status_code
        == 404
    )
    assert client.delete(f"/api/v1/tenders/{tid}", headers=headers_b).status_code == 404


def test_tender_pagination_and_status_filtering(client: TestClient) -> None:
    auth = _register(client, "page@comp.pk", "Page Co")
    headers = {"Authorization": f"Bearer {auth['access_token']}"}

    created_ids: list[str] = []
    for idx in range(5):
        res = client.post(
            "/api/v1/tenders",
            headers=headers,
            json={
                "title": f"Paginated Tender {idx + 1}",
                "reference_no": f"PG-{idx + 1}",
                "authority": "Federal PPRA",
                "jurisdiction": "Federal",
            },
        )
        assert res.status_code == 201
        created_ids.append(res.json()["id"])

    # Archive the first tender so Archived status filter can be verified
    arch = client.post(f"/api/v1/tenders/{created_ids[0]}/archive", headers=headers)
    assert arch.status_code == 200
    assert arch.json()["status"] == "Archived"

    # Active tenders (4 total), page_size=2 -> 2 pages without overlap
    p1 = client.get("/api/v1/tenders?page=1&page_size=2", headers=headers)
    p2 = client.get("/api/v1/tenders?page=2&page_size=2", headers=headers)
    assert p1.status_code == 200 and p2.status_code == 200
    assert p1.json()["total"] == 4
    assert p2.json()["total"] == 4
    p1_ids = {t["id"] for t in p1.json()["items"]}
    p2_ids = {t["id"] for t in p2.json()["items"]}
    assert len(p1_ids) == 2 and len(p2_ids) == 2
    assert p1_ids.isdisjoint(p2_ids)

    # Filter Archived with include_archived=true returns archived tender only
    arch_list = client.get(
        "/api/v1/tenders?status=Archived&include_archived=true", headers=headers
    )
    assert arch_list.status_code == 200
    assert arch_list.json()["total"] == 1
    assert arch_list.json()["items"][0]["id"] == created_ids[0]

    # Filter Draft returns only the 4 active Draft tenders
    draft_list = client.get("/api/v1/tenders?status=Draft", headers=headers)
    assert draft_list.status_code == 200
    assert draft_list.json()["total"] == 4

