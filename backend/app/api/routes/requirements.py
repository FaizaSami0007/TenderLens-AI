"""Extracted tender requirement listing, detail, and human review routes."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.analysis import (
    RequirementReviewUpdateRequest,
    TenderRequirementListResponse,
    TenderRequirementResponse,
)
from app.services.ai.analysis_service import (
    get_requirement_for_tenant,
    list_tender_requirements,
    review_requirement,
)

router = APIRouter()


@router.get("/tenders/{tender_id}/requirements", response_model=TenderRequirementListResponse)
def list_requirements(
    tender_id: uuid.UUID,
    category: str | None = Query(default=None),
    review_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderRequirementListResponse:
    """List extracted requirements for an authorized company tender."""
    items, total = list_tender_requirements(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        category=category,
        review_status=review_status,
        page=page,
        page_size=page_size,
    )
    return TenderRequirementListResponse(
        items=[TenderRequirementResponse.model_validate(r, from_attributes=True) for r in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/requirements/{requirement_id}", response_model=TenderRequirementResponse)
def get_requirement(
    requirement_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderRequirementResponse:
    """Retrieve a single requirement with source citation."""
    req = get_requirement_for_tenant(
        db, company_id=auth.company_id, requirement_id=requirement_id
    )
    return TenderRequirementResponse.model_validate(req, from_attributes=True)


@router.patch("/requirements/{requirement_id}", response_model=TenderRequirementResponse)
def update_requirement_review(
    requirement_id: uuid.UUID,
    payload: RequirementReviewUpdateRequest,
    auth: AuthContext = Depends(
        require_roles("Company Admin", "Tender Officer", "Reviewer")
    ),
    db: Session = Depends(get_db),
) -> TenderRequirementResponse:
    """Update human review status and notes for an extracted requirement."""
    req = review_requirement(
        db,
        company_id=auth.company_id,
        requirement_id=requirement_id,
        reviewer_id=auth.user.id,
        payload=payload,
    )
    return TenderRequirementResponse.model_validate(req, from_attributes=True)
