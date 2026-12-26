"""Authentication unit tests (Argon2id, JWT) and live API auth flow tests."""

import uuid

import jwt
import pytest
from fastapi.testclient import TestClient

from app.core.security import (
    create_access_token,
    decode_token,
    hash_password,
    validate_password_strength,
    verify_password,
)


def test_argon2id_hashing_and_verification() -> None:
    """Passwords hash with Argon2id and verify safely."""
    hashed = hash_password("SecurePass123")
    assert hashed.startswith("$argon2id$")
    assert verify_password("SecurePass123", hashed) is True
    assert verify_password("WrongPass123", hashed) is False


def test_weak_password_rejected() -> None:
    """Weak passwords (< 8 chars or missing digit/letter) raise ValueError."""
    with pytest.raises(ValueError):
        validate_password_strength("short1")
    with pytest.raises(ValueError):
        validate_password_strength("onlyletters")


def test_jwt_create_decode_and_type_rejection() -> None:
    """Access tokens decode with expected claims and reject invalid signatures/types."""
    uid = uuid.uuid4()
    cid = uuid.uuid4()
    token = create_access_token(user_id=uid, company_id=cid, role="Company Admin", token_version=1)
    claims = decode_token(token, expected_type="access")
    assert claims["sub"] == str(uid)
    assert claims["cid"] == str(cid)
    assert claims["tv"] == 1

    with pytest.raises(jwt.InvalidTokenError):
        decode_token(token, expected_type="refresh")

    with pytest.raises(jwt.InvalidTokenError):
        decode_token(token + "tampered", expected_type="access")


def test_register_login_me_and_logout_flow(client: TestClient) -> None:
    """Full registration, duplicate check, login, /auth/me, and logout token revocation."""
    reg_payload = {
        "full_name": "Tariq Mahmood",
        "email": "tariq@lahoresoft.pk",
        "password": "Password123",
        "company_name": "LahoreSoft Pvt Ltd",
    }
    res = client.post("/api/v1/auth/register", json=reg_payload)
    assert res.status_code == 201
    reg_body = res.json()
    assert reg_body["message"] == "Your workspace has been created. Please sign in to continue."
    assert "access_token" not in reg_body
    assert "refresh_token" not in reg_body
    assert "tl_refresh_token" not in client.cookies
    assert "tl_refresh_token" not in res.headers.get("set-cookie", "")

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "tariq@lahoresoft.pk", "password": "Password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]

    dup = client.post("/api/v1/auth/register", json=reg_payload)
    assert dup.status_code == 409

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "tariq@lahoresoft.pk", "password": "WrongPassword1"},
    )
    assert bad_login.status_code == 401

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "tariq@lahoresoft.pk"

    logout = client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert logout.status_code == 200

    after_logout = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert after_logout.status_code == 401
