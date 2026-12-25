"""Tender Workspace CRUD routes under /api/v1/tenders."""

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.tenders import (
    TenderCreateRequest,
    TenderListResponse,
    TenderResponse,
    TenderUpdateRequest,
)
from app.services.tenders.tender_service import (
    archive_tender,
    create_tender,
    delete_tender,
    get_tender_for_tenant,
    list_tenders,
    update_tender,
)

router = APIRouter()


@router.post("", response_model=TenderResponse, status_code=status.HTTP_201_CREATED)
def create_tender_route(
    payload: TenderCreateRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderResponse:
    """Create a new company-scoped tender workspace."""
    tender = create_tender(
        db, company_id=auth.company_id, user_id=auth.user.id, payload=payload
    )
    return TenderResponse.model_validate(tender, from_attributes=True)


@router.get("", response_model=TenderListResponse)
def list_tenders_route(
    q: str | None = Query(default=None, max_length=150),
    status_filter: str | None = Query(default=None, alias="status"),
    authority: str | None = Query(default=None, max_length=150),
    include_archived: bool = Query(default=False),
    sort_by: str = Query(default="created_at", pattern="^(created_at|submission_deadline)$"),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderListResponse:
    """List, search, filter, and sort tenders belonging to the user's company."""
    items, total = list_tenders(
        db,
        company_id=auth.company_id,
        q=q,
        status_filter=status_filter,
        authority=authority,
        include_archived=include_archived,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )
    return TenderListResponse(
        items=[TenderResponse.model_validate(t, from_attributes=True) for t in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{tender_id}", response_model=TenderResponse)
def get_tender_route(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderResponse:
    """Retrieve a company-owned tender workspace."""
    tender = get_tender_for_tenant(db, company_id=auth.company_id, tender_id=tender_id)
    return TenderResponse.model_validate(tender, from_attributes=True)


@router.patch("/{tender_id}", response_model=TenderResponse)
def update_tender_route(
    tender_id: uuid.UUID,
    payload: TenderUpdateRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderResponse:
    """Update permitted metadata on a company-owned tender."""
    tender = update_tender(
        db, company_id=auth.company_id, tender_id=tender_id, payload=payload
    )
    return TenderResponse.model_validate(tender, from_attributes=True)


@router.post("/{tender_id}/archive", response_model=TenderResponse)
def archive_tender_route(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderResponse:
    """Archive a company-owned tender while preserving documents and history."""
    tender = archive_tender(db, company_id=auth.company_id, tender_id=tender_id)
    return TenderResponse.model_validate(tender, from_attributes=True)


@router.delete("/{tender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tender_route(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a draft tender that has no documents or analysis history."""
    delete_tender(db, company_id=auth.company_id, tender_id=tender_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
