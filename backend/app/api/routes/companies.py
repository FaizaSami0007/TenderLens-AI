"""Tenant-scoped company profile endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.core.exceptions import AppError
from app.db.session import get_db
from app.models.company_project import CompanyProject
from app.schemas.company import CompanyProfileResponse, CompanyProfileUpdate
from app.schemas.proposal import CompanyProjectCreateRequest, CompanyProjectResponse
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


@router.get("/projects", response_model=list[CompanyProjectResponse])
def list_company_projects(
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[CompanyProjectResponse]:
    """List verified past-performance project records for the authenticated company."""
    rows = list(
        db.scalars(
            select(CompanyProject)
            .where(CompanyProject.company_id == auth.company_id)
            .order_by(CompanyProject.completion_date.desc().nulls_last())
        )
    )
    return [CompanyProjectResponse.model_validate(r, from_attributes=True) for r in rows]


@router.post(
    "/projects",
    response_model=CompanyProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_company_project(
    payload: CompanyProjectCreateRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> CompanyProjectResponse:
    """Create a past-performance project record for proposal reuse."""
    proj = CompanyProject(
        company_id=auth.company_id,
        title=payload.title.strip(),
        client=payload.client.strip() if payload.client else None,
        scope=payload.scope,
        value_amount=payload.value_amount,
        currency=payload.currency,
        completion_date=payload.completion_date,
        description=payload.description.strip(),
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)
    return CompanyProjectResponse.model_validate(proj, from_attributes=True)
