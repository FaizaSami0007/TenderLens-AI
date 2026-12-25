"""Tenant-isolated Tender Workspace CRUD service."""

import uuid

from fastapi import status
from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.ai_analysis_history import AIAnalysisHistory
from app.models.tender import Tender
from app.models.tender_document import TenderDocument
from app.schemas.tenders import TenderCreateRequest, TenderUpdateRequest


def _nullable_strip(val: str | None) -> str | None:
    if val is None:
        return None
    stripped = val.strip()
    return stripped if stripped else None


def create_tender(
    db: Session,
    *,
    company_id: uuid.UUID,
    user_id: uuid.UUID,
    payload: TenderCreateRequest,
) -> Tender:
    """Create a tender workspace scoped to company_id."""
    ref_no = _nullable_strip(payload.reference_no)
    if ref_no:
        dup = db.scalar(
            select(Tender).where(
                Tender.company_id == company_id,
                Tender.reference_no == ref_no,
            )
        )
        if dup is not None:
            raise AppError(
                status_code=status.HTTP_409_CONFLICT,
                code="DUPLICATE_REFERENCE_NO",
                message="A tender with this reference number already exists in your company.",
            )

    tender = Tender(
        company_id=company_id,
        title=payload.title.strip(),
        reference_no=ref_no,
        authority=payload.authority.strip(),
        jurisdiction=payload.jurisdiction.strip(),
        category=_nullable_strip(payload.category),
        description=payload.description,
        publication_date=payload.publication_date,
        submission_deadline=payload.submission_deadline,
        currency=_nullable_strip(payload.currency),
        estimated_value=payload.estimated_value,
        status="Draft",
        is_archived=False,
        created_by=user_id,
    )
    db.add(tender)
    db.commit()
    db.refresh(tender)
    return tender


def list_tenders(
    db: Session,
    *,
    company_id: uuid.UUID,
    q: str | None = None,
    status_filter: str | None = None,
    authority: str | None = None,
    include_archived: bool = False,
    sort_by: str = "created_at",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Tender], int]:
    """List, search, filter, and sort tenders strictly scoped to company_id."""
    conditions = [Tender.company_id == company_id]
    if not include_archived:
        conditions.append(Tender.is_archived.is_(False))
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        conditions.append(
            or_(Tender.title.ilike(pattern), Tender.reference_no.ilike(pattern))
        )
    if status_filter and status_filter.strip():
        conditions.append(Tender.status == status_filter.strip())
    if authority and authority.strip():
        conditions.append(Tender.authority.ilike(f"%{authority.strip()}%"))

    sort_col = (
        Tender.submission_deadline
        if sort_by == "submission_deadline"
        else Tender.created_at
    )
    order_expr = asc(sort_col) if sort_dir == "asc" else desc(sort_col)

    total = db.scalar(select(func.count(Tender.id)).where(*conditions)) or 0
    items = list(
        db.scalars(
            select(Tender)
            .where(*conditions)
            .order_by(order_expr, desc(Tender.id))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get_tender_for_tenant(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> Tender:
    """Fetch a tender strictly scoped to company_id."""
    tender = db.scalar(
        select(Tender).where(Tender.id == tender_id, Tender.company_id == company_id)
    )
    if tender is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="TENDER_NOT_FOUND",
            message="Tender workspace not found.",
        )
    return tender


def update_tender(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    payload: TenderUpdateRequest,
) -> Tender:
    """Update permitted metadata on a non-archived company tender."""
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    if tender.is_archived:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="TENDER_ARCHIVED",
            message="Archived tenders cannot be edited.",
        )

    data = payload.model_dump(exclude_unset=True)
    if "reference_no" in data:
        ref_no = _nullable_strip(data["reference_no"])
        if ref_no and ref_no != tender.reference_no:
            dup = db.scalar(
                select(Tender).where(
                    Tender.company_id == company_id,
                    Tender.reference_no == ref_no,
                    Tender.id != tender.id,
                )
            )
            if dup is not None:
                raise AppError(
                    status_code=status.HTTP_409_CONFLICT,
                    code="DUPLICATE_REFERENCE_NO",
                    message="A tender with this reference number already exists.",
                )
        tender.reference_no = ref_no

    if "title" in data and data["title"] is not None:
        tender.title = data["title"].strip()
    if "authority" in data and data["authority"] is not None:
        tender.authority = data["authority"].strip()
    if "jurisdiction" in data and data["jurisdiction"] is not None:
        tender.jurisdiction = data["jurisdiction"].strip()
    if "category" in data:
        tender.category = _nullable_strip(data["category"])
    if "description" in data:
        tender.description = data["description"]
    if "publication_date" in data:
        tender.publication_date = data["publication_date"]
    if "submission_deadline" in data:
        tender.submission_deadline = data["submission_deadline"]
    if "currency" in data:
        tender.currency = _nullable_strip(data["currency"])
    if "estimated_value" in data:
        tender.estimated_value = data["estimated_value"]

    db.commit()
    db.refresh(tender)
    return tender


def archive_tender(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> Tender:
    """Archive a tender while preserving all documents, requirements, and history."""
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    tender.is_archived = True
    tender.status = "Archived"
    db.commit()
    db.refresh(tender)
    return tender


def delete_tender(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> None:
    """Delete a tender only if it has no active documents or analysis history."""
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    has_docs = db.scalar(
        select(func.count(TenderDocument.id)).where(
            TenderDocument.tender_id == tender.id,
            TenderDocument.processing_status != "deleted",
        )
    )
    has_history = db.scalar(
        select(func.count(AIAnalysisHistory.id)).where(
            AIAnalysisHistory.tender_id == tender.id
        )
    )
    if (has_docs or 0) > 0 or (has_history or 0) > 0:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="TENDER_HAS_DEPENDENCIES",
            message=(
                "Tenders with uploaded documents or analysis history cannot be deleted. "
                "Archive the tender instead."
            ),
        )
    db.delete(tender)
    db.commit()
