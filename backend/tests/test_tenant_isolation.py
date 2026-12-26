"""Tenant isolation and cross-company IDOR protection tests."""

import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.company_membership import CompanyMembership


def test_cross_tenant_company_access_denied(client: TestClient) -> None:
    """User from Company A cannot access Company B's profile even with its UUID."""
    res_a = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Admin A",
            "email": "admina@compa.pk",
            "password": "Password123",
            "company_name": "Company A",
        },
    )
    res_b = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Admin B",
            "email": "adminb@compb.pk",
            "password": "Password123",
            "company_name": "Company B",
        },
    )
    assert res_a.status_code == 201
    assert res_b.status_code == 201
    login_a = client.post(
        "/api/v1/auth/login",
        json={"email": "admina@compa.pk", "password": "Password123"},
    )
    assert login_a.status_code == 200
    token_a = login_a.json()["access_token"]
    company_b_id = res_b.json()["company_id"]

    cross = client.get(
        f"/api/v1/company/{company_b_id}/profile",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert cross.status_code == 403
    assert cross.json()["error"]["code"] == "CROSS_TENANT_ACCESS_DENIED"

    guessed = client.get(
        f"/api/v1/company/{uuid.uuid4()}/profile",
        headers={"Authorization": f"Bearer {token_a}"},
    )
    assert guessed.status_code == 403


def test_membership_revocation_blocks_access(
    client: TestClient, pg_session: Session
) -> None:
    """Deactivating CompanyMembership immediately blocks further API access."""
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Revoked User",
            "email": "revoked@comp.pk",
            "password": "Password123",
            "company_name": "Revoke Co",
        },
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "revoked@comp.pk", "password": "Password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    user_id = uuid.UUID(res.json()["user_id"])

    membership = pg_session.query(CompanyMembership).filter_by(user_id=user_id).one()
    membership.is_active = False
    pg_session.commit()

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 403
