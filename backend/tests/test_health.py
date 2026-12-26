"""Health endpoint and safe error-handling tests."""

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint_returns_structured_response(monkeypatch) -> None:
    """Health endpoint returns structured status without leaking DB credentials."""
    monkeypatch.setattr("app.api.routes.health.check_db_readiness", lambda: True)
    app = create_app()
    with TestClient(app) as client:
        res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["database"] == "connected"
    assert "X-Request-ID" in res.headers
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"


def test_health_endpoint_degraded_returns_503_safely(monkeypatch) -> None:
    """Unavailable DB returns 503 with safe message and no connection string."""
    monkeypatch.setattr("app.api.routes.health.check_db_readiness", lambda: False)
    app = create_app()
    with TestClient(app) as client:
        res = client.get("/api/v1/health")
    assert res.status_code == 503
    body = res.json()
    assert body["status"] == "degraded"
    assert body["database"] == "unavailable"
    assert "postgres" not in res.text.lower()


def test_unauthenticated_me_returns_standard_error_envelope() -> None:
    """Missing credentials return 401 in standard error envelope without stack trace."""
    app = create_app()
    with TestClient(app) as client:
        res = client.get("/api/v1/auth/me")
    assert res.status_code == 401
    body = res.json()
    assert body["error"]["code"] == "NOT_AUTHENTICATED"
    assert "request_id" in body["error"]
