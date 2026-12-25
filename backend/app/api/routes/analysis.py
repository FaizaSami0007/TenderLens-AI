"""Tender AI analysis, job status, history, and retry routes."""

import uuid

from fastapi import APIRouter, Body, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.analysis import (
    AIAnalysisHistoryResponse,
    AnalysisJobResponse,
    StartAnalysisRequest,
)
from app.services.ai.analysis_service import (
    get_analysis_job_for_tenant,
    list_analysis_history_for_tenant,
    retry_failed_analysis_job,
    start_tender_analysis,
)
from app.services.ai.provider import AIProviderAdapter, get_ai_provider

router = APIRouter()


@router.post(
    "/{tender_id}/analyze",
    response_model=AnalysisJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_analysis(
    tender_id: uuid.UUID,
    payload: StartAnalysisRequest | None = Body(default=None),
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
    provider: AIProviderAdapter = Depends(get_ai_provider),
) -> AnalysisJobResponse:
    """Start structured AI requirement extraction for an extracted tender document."""
    doc_id = payload.tender_document_id if payload else None
    job = start_tender_analysis(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        provider=provider,
        tender_document_id=doc_id,
    )
    return AnalysisJobResponse.model_validate(job, from_attributes=True)


@router.get("/{tender_id}/jobs/{job_id}", response_model=AnalysisJobResponse)
def get_analysis_job(
    tender_id: uuid.UUID,
    job_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> AnalysisJobResponse:
    """Retrieve analysis job status and warnings."""
    job = get_analysis_job_for_tenant(
        db, company_id=auth.company_id, tender_id=tender_id, job_id=job_id
    )
    return AnalysisJobResponse.model_validate(job, from_attributes=True)


@router.post(
    "/{tender_id}/jobs/{job_id}/retry",
    response_model=AnalysisJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def retry_analysis_job(
    tender_id: uuid.UUID,
    job_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
    provider: AIProviderAdapter = Depends(get_ai_provider),
) -> AnalysisJobResponse:
    """Retry a failed analysis job without erasing earlier validated results."""
    job = retry_failed_analysis_job(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        job_id=job_id,
        user_id=auth.user.id,
        provider=provider,
    )
    return AnalysisJobResponse.model_validate(job, from_attributes=True)


@router.get("/{tender_id}/analysis-history", response_model=list[AIAnalysisHistoryResponse])
def get_analysis_history(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[AIAnalysisHistoryResponse]:
    """List immutable AI analysis history for an authorized tender."""
    history = list_analysis_history_for_tenant(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return [AIAnalysisHistoryResponse.model_validate(h, from_attributes=True) for h in history]
