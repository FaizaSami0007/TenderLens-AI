"""Tenant-scoped company profile endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.core.exceptions import AppError
from app.db.session import get_db
from app.schemas.company import CompanyProfileResponse, CompanyProfileUpdate
from app.services.company_service import get_company_for_tenant, update_company_for_tenant

router = APIRouter()


@router.get("/profile", response_model=CompanyProfileResponse)
def read_company_profile(
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> CompanyProfileResponse:
    """Return the authenticated user's active company profile."""
    company = get_company_for_tenant(db, auth.company_id)
    return CompanyProfileResponse.model_validate(company, from_attributes=True)


@router.put("/profile", response_model=CompanyProfileResponse)
def update_company_profile(
    payload: CompanyProfileUpdate,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> CompanyProfileResponse:
    """Update the authenticated user's active company profile."""
    company = update_company_for_tenant(db, auth.company_id, payload)
    return CompanyProfileResponse.model_validate(company, from_attributes=True)


@router.get("/{company_id}/profile", response_model=CompanyProfileResponse)
def read_company_profile_by_id(
    company_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> CompanyProfileResponse:
    """Strict tenant-isolation guard: rejects cross-company UUID access with 403."""
    if company_id != auth.company_id:
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="CROSS_TENANT_ACCESS_DENIED",
            message="You do not have permission to access this company workspace.",
        )
    company = get_company_for_tenant(db, auth.company_id)
    return CompanyProfileResponse.model_validate(company, from_attributes=True)
