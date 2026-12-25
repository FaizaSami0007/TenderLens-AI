"""Tender AI analysis orchestration, job lifecycle, history, and human review."""

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from fastapi import status
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.ai_analysis_history import AIAnalysisHistory
from app.models.analysis_job import AnalysisJob
from app.models.document_page import DocumentPage
from app.models.tender_document import TenderDocument
from app.models.tender_requirement import TenderRequirement
from app.schemas.analysis import RequirementReviewUpdateRequest
from app.services.ai.provider import AIProviderAdapter, AIProviderError, PageInput
from app.services.ai.validator import validate_extraction_output
from app.services.tenders.tender_service import get_tender_for_tenant

PROMPT_VERSION = "PROMPT-TENDER-001@1.0.0"
_ACTIVE_JOB_STATUSES = (
    "queued",
    "processing",
    "Queued",
    "Validating",
    "Extracting",
    "Analyzing",
    "Validating Results",
)


def start_tender_analysis(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    user_id: uuid.UUID,
    provider: AIProviderAdapter,
    tender_document_id: uuid.UUID | None = None,
) -> AnalysisJob:
    """Initiate bounded AI requirement extraction on an extracted tender document."""
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    if tender.is_archived:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="TENDER_ARCHIVED",
            message="Archived tenders cannot be analyzed.",
        )

    doc_query = select(TenderDocument).where(
        TenderDocument.tender_id == tender.id,
        TenderDocument.company_id == company_id,
        TenderDocument.processing_status != "deleted",
    )
    if tender_document_id is not None:
        doc_query = doc_query.where(TenderDocument.id == tender_document_id)
    else:
        doc_query = doc_query.order_by(TenderDocument.uploaded_at.desc())

    doc = db.scalar(doc_query)
    if doc is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="NO_TENDER_DOCUMENT",
            message="Upload a tender PDF before starting analysis.",
        )

    if doc.extracted_page_count < 1:
        raise AppError(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="NO_EXTRACTED_TEXT",
            message="This PDF has no digitally extracted text pages available for analysis.",
        )

    active_job = db.scalar(
        select(AnalysisJob).where(
            AnalysisJob.tender_document_id == doc.id,
            AnalysisJob.status.in_(_ACTIVE_JOB_STATUSES),
        )
    )
    if active_job is not None:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="ANALYSIS_ALREADY_RUNNING",
            message="An analysis job is already active for this document.",
        )

    pages = list(
        db.scalars(
            select(DocumentPage)
            .where(
                DocumentPage.tender_document_id == doc.id,
                DocumentPage.company_id == company_id,
            )
            .order_by(DocumentPage.page_no.asc())
        )
    )
    valid_pages_by_doc: dict[uuid.UUID, dict[int, tuple[str, str]]] = {
        doc.id: {p.page_no: (p.raw_text, p.extraction_status) for p in pages}
    }
    extracted_inputs = [
        PageInput(document_id=doc.id, page_no=p.page_no, raw_text=p.raw_text)
        for p in pages
        if p.extraction_status == "extracted"
    ]

    now = datetime.now(UTC)
    job = AnalysisJob(
        tender_id=tender.id,
        tender_document_id=doc.id,
        company_id=company_id,
        status="processing",
        progress_pct=15,
        current_stage="Invoking AI requirement extraction",
        provider_name=provider.provider_name,
        model_id=provider.model_id,
        prompt_version=PROMPT_VERSION,
        triggered_by=user_id,
        started_at=now,
    )
    db.add(job)
    db.flush()

    try:
        provider_res = provider.extract_requirements(
            tender_title=tender.title,
            authority=tender.authority,
            jurisdiction=tender.jurisdiction,
            pages=extracted_inputs,
            prompt_version=PROMPT_VERSION,
        )
        validated = validate_extraction_output(
            raw_payload=provider_res.raw_payload,
            valid_pages_by_doc=valid_pages_by_doc,
        )
    except AIProviderError as exc:
        job.status = "failed"
        job.progress_pct = 0
        job.current_stage = "Analysis failed"
        job.error_code = exc.code
        job.error_message = exc.message
        job.completed_at = datetime.now(UTC)
        db.add(
            AIAnalysisHistory(
                tender_id=tender.id,
                company_id=company_id,
                job_id=job.id,
                task_type="requirement_extraction",
                provider_name=provider.provider_name,
                model_id=provider.model_id,
                prompt_version=PROMPT_VERSION,
                status="failed",
                error_message=exc.message,
                triggered_by=user_id,
            )
        )
        db.commit()
        raise AppError(
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
        ) from exc

    # Replace only unreviewed AI requirements for this document; preserve human-reviewed rows
    db.execute(
        delete(TenderRequirement).where(
            TenderRequirement.tender_id == tender.id,
            TenderRequirement.source_document_id == doc.id,
            TenderRequirement.review_status == "Pending Review",
        )
    )
    db.flush()

    for item in validated.items:
        c = item.candidate
        db.add(
            TenderRequirement(
                tender_id=tender.id,
                company_id=company_id,
                source_document_id=c.source_document_id,
                category=c.category,
                requirement_text=c.requirement_text.strip(),
                mandatory=c.mandatory,
                page_no=c.page_no,
                source_pages=item.source_pages,
                section_ref=c.section_ref,
                source_quote=c.source_quote.strip(),
                confidence=Decimal(str(round(c.confidence, 3))),
                extraction_status=c.extraction_status,
                validation_status=item.validation_status,
                review_status="Pending Review",
            )
        )

    final_status = "completed_with_warnings" if validated.warnings else "completed"
    job.status = final_status
    job.progress_pct = 100
    job.current_stage = "Completed"
    job.warnings_json = validated.warnings or None
    job.completed_at = datetime.now(UTC)
    tender.status = "Completed"

    db.add(
        AIAnalysisHistory(
            tender_id=tender.id,
            company_id=company_id,
            job_id=job.id,
            task_type="requirement_extraction",
            provider_name=provider.provider_name,
            model_id=provider.model_id,
            prompt_version=PROMPT_VERSION,
            status=final_status,
            input_tokens=provider_res.input_tokens,
            output_tokens=provider_res.output_tokens,
            triggered_by=user_id,
        )
    )
    db.commit()
    db.refresh(job)
    return job


def get_analysis_job_for_tenant(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID, job_id: uuid.UUID
) -> AnalysisJob:
    get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    job = db.scalar(
        select(AnalysisJob).where(
            AnalysisJob.id == job_id,
            AnalysisJob.tender_id == tender_id,
            AnalysisJob.company_id == company_id,
        )
    )
    if job is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="JOB_NOT_FOUND",
            message="Analysis job not found.",
        )
    return job


def list_analysis_history_for_tenant(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> list[AIAnalysisHistory]:
    get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    return list(
        db.scalars(
            select(AIAnalysisHistory)
            .where(
                AIAnalysisHistory.tender_id == tender_id,
                AIAnalysisHistory.company_id == company_id,
            )
            .order_by(AIAnalysisHistory.created_at.desc())
        )
    )


def retry_failed_analysis_job(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    job_id: uuid.UUID,
    user_id: uuid.UUID,
    provider: AIProviderAdapter,
) -> AnalysisJob:
    job = get_analysis_job_for_tenant(
        db, company_id=company_id, tender_id=tender_id, job_id=job_id
    )
    if job.status not in ("failed", "Failed"):
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="JOB_NOT_RETRYABLE",
            message="Only failed analysis jobs can be retried.",
        )
    return start_tender_analysis(
        db,
        company_id=company_id,
        tender_id=tender_id,
        user_id=user_id,
        provider=provider,
        tender_document_id=job.tender_document_id,
    )


def list_tender_requirements(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    category: str | None = None,
    review_status: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[TenderRequirement], int]:
    get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    conditions = [
        TenderRequirement.tender_id == tender_id,
        TenderRequirement.company_id == company_id,
    ]
    if category and category.strip():
        conditions.append(TenderRequirement.category == category.strip())
    if review_status and review_status.strip():
        conditions.append(TenderRequirement.review_status == review_status.strip())

    total = db.scalar(select(func.count(TenderRequirement.id)).where(*conditions)) or 0
    items = list(
        db.scalars(
            select(TenderRequirement)
            .where(*conditions)
            .order_by(
                TenderRequirement.page_no.asc().nulls_last(),
                TenderRequirement.created_at.asc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get_requirement_for_tenant(
    db: Session, *, company_id: uuid.UUID, requirement_id: uuid.UUID
) -> TenderRequirement:
    req = db.scalar(
        select(TenderRequirement).where(
            TenderRequirement.id == requirement_id,
            TenderRequirement.company_id == company_id,
        )
    )
    if req is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="REQUIREMENT_NOT_FOUND",
            message="Tender requirement not found.",
        )
    return req


def review_requirement(
    db: Session,
    *,
    company_id: uuid.UUID,
    requirement_id: uuid.UUID,
    reviewer_id: uuid.UUID,
    payload: RequirementReviewUpdateRequest,
) -> TenderRequirement:
    req = get_requirement_for_tenant(
        db, company_id=company_id, requirement_id=requirement_id
    )
    if payload.requirement_text is not None:
        req.requirement_text = payload.requirement_text.strip()
    if payload.category is not None:
        req.category = payload.category
    if payload.mandatory is not None:
        req.mandatory = payload.mandatory
    if payload.reviewer_notes is not None:
        req.reviewer_notes = payload.reviewer_notes
    req.review_status = payload.review_status
    req.reviewed_by = reviewer_id
    req.reviewed_at = datetime.now(UTC)
    db.commit()
    db.refresh(req)
    return req
