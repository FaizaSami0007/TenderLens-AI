"""Authentication and workspace onboarding business logic."""

import uuid
from datetime import UTC, datetime

import jwt
from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.company import Company
from app.models.company_membership import CompanyMembership
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest


def register_user_and_company(
    db: Session, payload: RegisterRequest
) -> tuple[User, Company, CompanyMembership, str, str]:
    """Create a user, company workspace, and Company Admin membership atomically."""
    normalized_email = payload.email.strip().lower()
    existing = db.scalar(select(User).where(User.email == normalized_email))
    if existing is not None:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="EMAIL_ALREADY_EXISTS",
            message="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        is_active=True,
        token_version=1,
    )
    company = Company(name=payload.company_name.strip())
    db.add_all([user, company])
    db.flush()

    membership = CompanyMembership(
        user_id=user.id,
        company_id=company.id,
        role="Company Admin",
        is_active=True,
    )
    db.add(membership)
    db.commit()
    db.refresh(user)
    db.refresh(company)
    db.refresh(membership)

    access_token = create_access_token(
        user_id=user.id,
        company_id=company.id,
        role=membership.role,
        token_version=user.token_version,
    )
    refresh_token = create_refresh_token(
        user_id=user.id,
        company_id=company.id,
        role=membership.role,
        token_version=user.token_version,
    )
    return user, company, membership, access_token, refresh_token


def authenticate_user(
    db: Session, payload: LoginRequest
) -> tuple[User, CompanyMembership, str, str]:
    """Verify credentials safely without revealing whether the email exists."""
    normalized_email = payload.email.strip().lower()
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not user.is_active or not verify_password(
        payload.password, user.password_hash
    ):
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_CREDENTIALS",
            message="Invalid email or password.",
        )

    membership = db.scalar(
        select(CompanyMembership)
        .where(
            CompanyMembership.user_id == user.id,
            CompanyMembership.is_active.is_(True),
        )
        .order_by(CompanyMembership.created_at.asc())
    )
    if membership is None:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="NO_ACTIVE_WORKSPACE",
            message="No active company workspace found for this account.",
        )

    user.last_login_at = datetime.now(UTC)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
        token_version=user.token_version,
    )
    refresh_token = create_refresh_token(
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
        token_version=user.token_version,
    )
    return user, membership, access_token, refresh_token


def refresh_user_session(
    db: Session, refresh_token: str | None
) -> tuple[User, CompanyMembership, str, str]:
    """Validate refresh JWT, enforce token_version replay protection, and rotate tokens."""
    if not refresh_token:
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_REFRESH_TOKEN",
            message="Refresh session is missing or expired.",
        )

    try:
        payload = decode_token(refresh_token, expected_type="refresh")
        user_id = uuid.UUID(str(payload["sub"]))
        company_id = uuid.UUID(str(payload["cid"]))
        token_version = int(payload["tv"])
    except (jwt.PyJWTError, KeyError, ValueError, TypeError) as exc:
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_REFRESH_TOKEN",
            message="Refresh session is invalid or expired.",
        ) from exc

    user = db.get(User, user_id)
    if user is None or not user.is_active or user.token_version != token_version:
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_REFRESH_TOKEN",
            message="Refresh session has been revoked.",
        )

    membership = db.scalar(
        select(CompanyMembership).where(
            CompanyMembership.user_id == user.id,
            CompanyMembership.company_id == company_id,
            CompanyMembership.is_active.is_(True),
        )
    )
    if membership is None:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="NO_ACTIVE_WORKSPACE",
            message="No active company workspace found for this account.",
        )

    # Rotate token_version so any prior refresh token cannot be replayed
    user.token_version += 1
    db.commit()
    db.refresh(user)

    new_access_token = create_access_token(
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
        token_version=user.token_version,
    )
    new_refresh_token = create_refresh_token(
        user_id=user.id,
        company_id=membership.company_id,
        role=membership.role,
        token_version=user.token_version,
    )
    return user, membership, new_access_token, new_refresh_token


def revoke_user_tokens(db: Session, user: User) -> None:
    """Increment token_version to invalidate all active JWTs for this user."""
    user.token_version += 1
    db.commit()
