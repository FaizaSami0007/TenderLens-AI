"""Phase 10 Proposal Workspace, Compliance Matrix, Versioning, and DOCX Export routes."""

import uuid

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.proposal import (
    PopulateTemplatesRequest,
    ProposalComplianceMatrixItem,
    ProposalComplianceResponseRecord,
    ProposalComplianceResponseUpdateRequest,
    ProposalReadinessResponse,
    ProposalSectionResponse,
    ProposalSectionUpdateRequest,
    ProposalVersionCreateRequest,
    ProposalVersionResponse,
    ProposalWorkspaceResponse,
)
from app.services.proposal.drafting_service import ADVISORY_DISCLAIMER, ProposalService
from app.services.proposal.export_service import build_proposal_docx

router = APIRouter()

_EDIT_ROLES = ("Company Admin", "Tender Officer", "Reviewer")


@router.post(
    "/tenders/{tender_id}/proposal",
    response_model=ProposalWorkspaceResponse,
)
@router.get(
    "/tenders/{tender_id}/proposal",
    response_model=ProposalWorkspaceResponse,
)
def get_or_init_proposal(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ProposalWorkspaceResponse:
    """Initialize or retrieve the proposal workspace for an authorized tender."""
    sections = ProposalService.initialize_or_get(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
    )
    readiness = ProposalService.get_readiness_summary(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    versions = ProposalService.list_versions(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return ProposalWorkspaceResponse(
        tender_id=tender_id,
        sections=[
            ProposalSectionResponse.model_validate(s, from_attributes=True) for s in sections
        ],
        readiness=ProposalReadinessResponse(**readiness),
        versions=[
            ProposalVersionResponse.model_validate(v, from_attributes=True) for v in versions
        ],
        advisory_disclaimer=ADVISORY_DISCLAIMER,
    )


@router.post(
    "/tenders/{tender_id}/proposal/populate",
    response_model=list[ProposalSectionResponse],
)
def populate_proposal_templates(
    tender_id: uuid.UUID,
    payload: PopulateTemplatesRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> list[ProposalSectionResponse]:
    """Re-populate deterministic sections strictly from verified DB records."""
    sections = ProposalService.populate_templates(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        section_keys=payload.section_keys,
    )
    return [ProposalSectionResponse.model_validate(s, from_attributes=True) for s in sections]


@router.patch(
    "/tenders/{tender_id}/proposal/sections/{section_key}",
    response_model=ProposalSectionResponse,
)
def update_proposal_section(
    tender_id: uuid.UUID,
    section_key: str,
    payload: ProposalSectionUpdateRequest,
    auth: AuthContext = Depends(require_roles(*_EDIT_ROLES)),
    db: Session = Depends(get_db),
) -> ProposalSectionResponse:
    """Update a proposal section's content and/or review state with optimistic locking."""
    sec = ProposalService.update_section(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        section_key=section_key,
        user_id=auth.user.id,
        role=auth.membership.role,
        content=payload.content,
        state=payload.state,
        expected_edit_version=payload.expected_edit_version,
    )
    return ProposalSectionResponse.model_validate(sec, from_attributes=True)


@router.get(
    "/tenders/{tender_id}/proposal/compliance-matrix",
    response_model=list[ProposalComplianceMatrixItem],
)
def get_proposal_compliance_matrix(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ProposalComplianceMatrixItem]:
    """Return requirement-by-requirement compliance status and editable proposal response."""
    items = ProposalService.get_compliance_matrix(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return [ProposalComplianceMatrixItem(**item) for item in items]


@router.put(
    "/tenders/{tender_id}/proposal/compliance-matrix/{requirement_id}",
    response_model=ProposalComplianceResponseRecord,
)
def update_proposal_compliance_response(
    tender_id: uuid.UUID,
    requirement_id: uuid.UUID,
    payload: ProposalComplianceResponseUpdateRequest,
    auth: AuthContext = Depends(require_roles(*_EDIT_ROLES)),
    db: Session = Depends(get_db),
) -> ProposalComplianceResponseRecord:
    """Save a proposal response for a requirement without mutating Phase 8 ComplianceResult."""
    row = ProposalService.update_compliance_response(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        requirement_id=requirement_id,
        user_id=auth.user.id,
        response_text=payload.response_text,
        review_state=payload.review_state,
    )
    return ProposalComplianceResponseRecord.model_validate(row, from_attributes=True)


@router.get(
    "/tenders/{tender_id}/proposal/versions",
    response_model=list[ProposalVersionResponse],
)
def list_proposal_versions(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ProposalVersionResponse]:
    """List immutable proposal version snapshots for an authorized tender."""
    versions = ProposalService.list_versions(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return [ProposalVersionResponse.model_validate(v, from_attributes=True) for v in versions]


@router.post(
    "/tenders/{tender_id}/proposal/versions",
    response_model=ProposalVersionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_proposal_version(
    tender_id: uuid.UUID,
    payload: ProposalVersionCreateRequest,
    auth: AuthContext = Depends(require_roles(*_EDIT_ROLES)),
    db: Session = Depends(get_db),
) -> ProposalVersionResponse:
    """Create a new immutable snapshot of the current proposal draft."""
    draft = ProposalService.create_version_snapshot(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        title=payload.title,
        version_note=payload.version_note,
    )
    return ProposalVersionResponse.model_validate(draft, from_attributes=True)


@router.post(
    "/tenders/{tender_id}/proposal/versions/{version_id}/restore",
    response_model=ProposalVersionResponse,
)
def restore_proposal_version(
    tender_id: uuid.UUID,
    version_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> ProposalVersionResponse:
    """Restore an earlier snapshot into working sections and append a new version entry."""
    restored = ProposalService.restore_version(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        version_id=version_id,
        user_id=auth.user.id,
    )
    return ProposalVersionResponse.model_validate(restored, from_attributes=True)


@router.get("/tenders/{tender_id}/proposal/export")
def export_proposal_docx(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> Response:
    """Stream a private OOXML .docx proposal draft without storing public static files."""
    content, filename = build_proposal_docx(
        db, company_id=auth.company_id, tender_id=tender_id
    )
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
