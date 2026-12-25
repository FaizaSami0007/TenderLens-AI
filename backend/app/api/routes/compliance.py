"""Phase 8 evidence matching, compliance assessment, and audit history API routes."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.models.company_document import CompanyDocument
from app.models.requirement_evidence import RequirementEvidence
from app.schemas.compliance import (
    AttachEvidenceRequest,
    CandidateEvidenceResponse,
    ComplianceAssessmentUpdateRequest,
    ComplianceAuditHistoryResponse,
    ComplianceResultResponse,
    RequirementEvidenceResponse,
    TenderComplianceOverviewResponse,
)
from app.services.matching.compliance_service import (
    assess_requirement_compliance,
    attach_evidence_to_requirement,
    get_candidate_evidence_for_requirement,
    get_tender_compliance_overview,
    list_requirement_audit_history,
    list_requirement_evidence,
    remove_evidence_link,
)

router = APIRouter()

_REVIEW_ROLES = ("Company Admin", "Tender Officer", "Reviewer")


def _to_evidence_response(
    link: RequirementEvidence, doc: CompanyDocument | None
) -> RequirementEvidenceResponse:
    return RequirementEvidenceResponse(
        id=link.id,
        requirement_id=link.requirement_id,
        company_document_id=link.company_document_id,
        document_filename=doc.filename if doc else None,
        document_type=doc.document_type if doc else None,
        document_status=doc.status if doc else None,
        expiry_date=doc.expiry_date if doc else None,
        expiry_date_source=doc.expiry_date_source if doc else None,
        link_source=link.link_source,
        review_status=link.review_status,
        rationale=link.rationale,
        reviewed_by=link.reviewed_by,
        reviewed_at=link.reviewed_at,
        created_at=link.created_at,
        updated_at=link.updated_at,
    )


@router.get(
    "/requirements/{requirement_id}/candidates",
    response_model=list[CandidateEvidenceResponse],
)
def list_candidate_evidence(
    requirement_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[CandidateEvidenceResponse]:
    """Return deterministic, explainable candidate evidence suggestions."""
    matches = get_candidate_evidence_for_requirement(
        db, company_id=auth.company_id, requirement_id=requirement_id
    )
    return [
        CandidateEvidenceResponse(
            company_document_id=m.company_document_id,
            filename=m.filename,
            document_type=m.document_type,
            status=m.status,
            processing_status=m.processing_status,
            relevance_score=m.relevance_score,
            matched_signals=m.matched_signals,
            matched_pages=m.matched_pages,
            expiry_date=m.expiry_date,
            expiry_date_source=m.expiry_date_source,
            expiry_warning=m.expiry_warning,
            notice=m.notice,
        )
        for m in matches
    ]


@router.get(
    "/requirements/{requirement_id}/evidence",
    response_model=list[RequirementEvidenceResponse],
)
def get_linked_evidence(
    requirement_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[RequirementEvidenceResponse]:
    """List company evidence documents linked to a tender requirement."""
    pairs = list_requirement_evidence(
        db, company_id=auth.company_id, requirement_id=requirement_id
    )
    return [_to_evidence_response(link, doc) for link, doc in pairs]


@router.post(
    "/requirements/{requirement_id}/evidence",
    response_model=RequirementEvidenceResponse,
    status_code=status.HTTP_201_CREATED,
)
def attach_evidence(
    requirement_id: uuid.UUID,
    payload: AttachEvidenceRequest,
    auth: AuthContext = Depends(require_roles(*_REVIEW_ROLES)),
    db: Session = Depends(get_db),
) -> RequirementEvidenceResponse:
    """Attach a company evidence document to a requirement for human review."""
    link = attach_evidence_to_requirement(
        db,
        company_id=auth.company_id,
        requirement_id=requirement_id,
        company_document_id=payload.company_document_id,
        reviewer_id=auth.user.id,
        rationale=payload.rationale,
    )
    pairs = list_requirement_evidence(
        db, company_id=auth.company_id, requirement_id=requirement_id
    )
    for lnk, doc in pairs:
        if lnk.id == link.id:
            return _to_evidence_response(lnk, doc)
    return _to_evidence_response(link, None)


@router.delete(
    "/requirements/{requirement_id}/evidence/{link_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_evidence_link(
    requirement_id: uuid.UUID,
    link_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles(*_REVIEW_ROLES)),
    db: Session = Depends(get_db),
) -> Response:
    """Remove an evidence link from a tender requirement."""
    remove_evidence_link(
        db,
        company_id=auth.company_id,
        requirement_id=requirement_id,
        link_id=link_id,
        reviewer_id=auth.user.id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put(
    "/requirements/{requirement_id}/compliance",
    response_model=ComplianceResultResponse,
)
def update_compliance_assessment(
    requirement_id: uuid.UUID,
    payload: ComplianceAssessmentUpdateRequest,
    auth: AuthContext = Depends(require_roles(*_REVIEW_ROLES)),
    db: Session = Depends(get_db),
) -> ComplianceResultResponse:
    """Record a human-reviewed compliance decision and append an audit log entry."""
    result = assess_requirement_compliance(
        db,
        company_id=auth.company_id,
        requirement_id=requirement_id,
        reviewer_id=auth.user.id,
        payload=payload,
    )
    return ComplianceResultResponse.model_validate(result, from_attributes=True)


@router.get(
    "/requirements/{requirement_id}/audit-history",
    response_model=list[ComplianceAuditHistoryResponse],
)
def get_audit_history(
    requirement_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ComplianceAuditHistoryResponse]:
    """List append-only compliance assessment audit entries for a requirement."""
    entries = list_requirement_audit_history(
        db, company_id=auth.company_id, requirement_id=requirement_id
    )
    return [
        ComplianceAuditHistoryResponse.model_validate(e, from_attributes=True)
        for e in entries
    ]


@router.get(
    "/tenders/{tender_id}/compliance",
    response_model=TenderComplianceOverviewResponse,
)
def get_compliance_overview(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderComplianceOverviewResponse:
    """Return tender-level compliance summary counts and requirement checklist."""
    data = get_tender_compliance_overview(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return TenderComplianceOverviewResponse(**data)
