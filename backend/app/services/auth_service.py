"""Authentication and workspace onboarding business logic."""

from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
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


def revoke_user_tokens(db: Session, user: User) -> None:
    """Increment token_version to invalidate all active JWTs for this user."""
    user.token_version += 1
    db.commit()
