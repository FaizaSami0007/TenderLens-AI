"""Argon2id password hashing and JWT access/refresh token utilities (ADR-002)."""

import re
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.core.config import get_settings

_password_hasher = PasswordHasher()


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against an Argon2id hash."""
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except VerifyMismatchError:
        return False


def validate_password_strength(password: str) -> None:
    """Enforce minimum password policy (>= 8 chars, letter and digit)."""
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValueError("Password must contain at least one letter and one number.")


def _create_token(
    *,
    subject: str,
    company_id: str,
    role: str,
    token_version: int,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "cid": company_id,
        "role": role,
        "tv": token_version,
        "type": token_type,
        "iss": settings.APP_NAME,
        "iat": now,
        "exp": now + expires_delta,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=settings.JWT_ALGORITHM,
    )


def create_access_token(
    *, user_id: uuid.UUID, company_id: uuid.UUID, role: str, token_version: int
) -> str:
    """Create a short-lived JWT access token."""
    settings = get_settings()
    return _create_token(
        subject=str(user_id),
        company_id=str(company_id),
        role=role,
        token_version=token_version,
        token_type="access",
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(
    *, user_id: uuid.UUID, company_id: uuid.UUID, role: str, token_version: int
) -> str:
    """Create an HttpOnly refresh token."""
    settings = get_settings()
    return _create_token(
        subject=str(user_id),
        company_id=str(company_id),
        role=role,
        token_version=token_version,
        token_type="refresh",
        expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any]:
    """Decode and validate JWT signature, expiry, issuer, and token type."""
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY.get_secret_value(),
        algorithms=[settings.JWT_ALGORITHM],
        issuer=settings.APP_NAME,
        options={"require": ["sub", "cid", "role", "tv", "type", "exp", "iss"]},
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("Unexpected token type.")
    return payload
