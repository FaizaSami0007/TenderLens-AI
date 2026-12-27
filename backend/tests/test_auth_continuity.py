"""Tests for Phase 14C.1C.2 refresh-token rotation, replay protection, CSRF, and cookie security."""

import uuid

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app
from tests.conftest import PG_SKIP_REASON, PG_TEST_AVAILABLE


@pytest.mark.skipif(not PG_TEST_AVAILABLE, reason=PG_SKIP_REASON)
def test_refresh_rotates_token_and_blocks_replay_and_logout() -> None:
    """Refresh rotates token_version, rejects replayed cookies, and invalidates on logout."""
    app = create_app()
    with TestClient(app) as client:
        unique_email = f"refresh.{uuid.uuid4().hex[:10]}@example.com"
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "full_name": "Refresh Tester",
                "email": unique_email,
                "password": "Password123",
                "company_name": "Refresh Co",
            },
        )
        assert reg.status_code == 201
        assert "access_token" not in reg.json()
        assert not client.cookies.get("tl_refresh_token")

        login = client.post(
            "/api/v1/auth/login",
            json={"email": unique_email, "password": "Password123"},
        )
        assert login.status_code == 200
        first_access = login.json()["access_token"]
        first_cookie = client.cookies.get("tl_refresh_token")
        assert first_cookie

        # 1. Valid refresh rotates both access and refresh tokens
        ref = client.post("/api/v1/auth/refresh")
        assert ref.status_code == 200
        second_access = ref.json()["access_token"]
        second_cookie = client.cookies.get("tl_refresh_token")
        assert second_access != first_access
        assert second_cookie and second_cookie != first_cookie

        # 2. Replaying the old refresh cookie must fail (401)
        replay = client.post(
            "/api/v1/auth/refresh",
            headers={"Cookie": f"tl_refresh_token={first_cookie}"},
        )
        assert replay.status_code == 401
        assert replay.json()["error"]["code"] == "INVALID_REFRESH_TOKEN"

        # 3. Logout revokes token_version and clears cookie
        out = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {second_access}"},
        )
        assert out.status_code == 200

        # 4. Refresh after logout must fail (401)
        after_logout = client.post(
            "/api/v1/auth/refresh",
            headers={"Cookie": f"tl_refresh_token={second_cookie}"},
        )
        assert after_logout.status_code == 401


def test_refresh_rejects_missing_cookie_and_cross_origin_csrf(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing refresh cookie returns 401; untrusted Origin in production returns 403."""
    app = create_app()
    with TestClient(app) as client:
        res = client.post("/api/v1/auth/refresh")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "INVALID_REFRESH_TOKEN"

    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("JWT_SECRET_KEY", "z" * 40)
    monkeypatch.setenv("FRONTEND_ORIGIN", "https://tenderlens-ai.vercel.app")
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://tenderlens_app:pass@127.0.0.1:5432/tenderlens"
    )
    monkeypatch.setenv(
        "DIRECT_DATABASE_URL", "postgresql+psycopg://postgres:pass@127.0.0.1:5432/tenderlens"
    )
    get_settings.cache_clear()
    try:
        prod_app = create_app()
        with TestClient(prod_app) as prod_client:
            csrf_res = prod_client.post(
                "/api/v1/auth/refresh",
                headers={"Origin": "https://evil.example.com"},
            )
        assert csrf_res.status_code == 403
        assert csrf_res.json()["error"]["code"] == "CSRF_ORIGIN_MISMATCH"

        preview_host = "tenderlens-ai-preview-2x40getgy-faizasami0007-9037.vercel.app"
        with TestClient(prod_app) as same_origin_client:
            same_origin_res = same_origin_client.post(
                "/api/v1/auth/refresh",
                headers={
                    "Origin": f"https://{preview_host}",
                    "X-Forwarded-Proto": "https",
                    "X-Forwarded-Host": preview_host,
                },
            )
        # Same-origin Vercel Preview URL must pass CSRF origin check (401 missing cookie, not 403)
        assert same_origin_res.status_code == 401
        assert same_origin_res.json()["error"]["code"] == "INVALID_REFRESH_TOKEN"
    finally:
        get_settings.cache_clear()
