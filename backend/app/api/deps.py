"""Reusable authentication, active membership, RBAC, and tenant isolation dependencies."""

import uuid
from collections.abc import Callable
from dataclasses import dataclass

import jwt
from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import decode_token
from app.db.session import get_db
from app.models.company import Company
from app.models.company_membership import CompanyMembership
from app.models.user import User

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthContext:
    """Verified user, company, and membership context for the current request."""

    user: User
    company: Company
    membership: CompanyMembership
    company_id: uuid.UUID
    role: str


def get_current_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> AuthContext:
    """Validate Bearer JWT, token_version, user active state, and active company membership."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="NOT_AUTHENTICATED",
            message="Authentication credentials were not provided.",
        )

    try:
        payload = decode_token(credentials.credentials, expected_type="access")
        user_id = uuid.UUID(str(payload["sub"]))
        company_id = uuid.UUID(str(payload["cid"]))
        token_version = int(payload["tv"])
    except (jwt.PyJWTError, ValueError, KeyError) as exc:
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_TOKEN",
            message="Invalid or expired authentication token.",
        ) from exc

    row = db.execute(
        select(User, CompanyMembership, Company)
        .outerjoin(
            CompanyMembership,
            (CompanyMembership.user_id == User.id)
            & (CompanyMembership.company_id == company_id)
            & (CompanyMembership.is_active.is_(True)),
        )
        .outerjoin(Company, Company.id == CompanyMembership.company_id)
        .where(User.id == user_id)
    ).first()

    if row is None or not row[0].is_active or row[0].token_version != token_version:
        raise AppError(
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="INVALID_TOKEN",
            message="Authentication session is invalid or expired.",
        )

    user, membership, company = row
    if membership is None:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="MEMBERSHIP_REQUIRED",
            message="Active company workspace membership is required.",
        )

    if company is None:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="WORKSPACE_UNAVAILABLE",
            message="Company workspace is not accessible.",
        )

    return AuthContext(
        user=user,
        company=company,
        membership=membership,
        company_id=company.id,
        role=membership.role,
    )


def require_roles(*allowed_roles: str) -> Callable[[AuthContext], AuthContext]:
    """Return a dependency enforcing that the caller holds one of allowed_roles."""

    def _check_role(auth: AuthContext = Depends(get_current_auth)) -> AuthContext:
        if auth.role not in allowed_roles:
            raise AppError(
                status_code=status.HTTP_403_FORBIDDEN,
                code="INSUFFICIENT_ROLE",
                message="You do not have permission to perform this action.",
            )
        return auth

    return _check_role
