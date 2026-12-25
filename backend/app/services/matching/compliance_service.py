"""Evidence linking, human compliance assessment, and append-only audit trail service."""

import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.company_document import CompanyDocument
from app.models.compliance_audit_history import ComplianceAuditHistory
from app.models.compliance_result import ComplianceResult
from app.models.requirement_evidence import RequirementEvidence
from app.models.tender_requirement import TenderRequirement
from app.schemas.compliance import (
    CompanyDocumentValidityUpdate,
    ComplianceAssessmentUpdateRequest,
)
from app.services.ai.analysis_service import get_requirement_for_tenant
from app.services.documents.document_service import get_company_document_for_tenant
from app.services.matching.candidate_matcher import (
    CandidateEvidenceMatch,
    find_candidate_evidence,
)
from app.services.tenders.tender_service import get_tender_for_tenant

ADVISORY_DISCLAIMER = (
    "Internal workflow & evidence-review indicator only. Does not represent official "
    "procurement eligibility, legal compliance, or tender-winning probability."
)


def _assert_tender_mutable(db: Session, company_id: uuid.UUID, tender_id: uuid.UUID) -> None:
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    if tender.is_archived:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="TENDER_ARCHIVED",
            message="Archived tenders cannot be modified.",
        )


def list_requirement_evidence(
    db: Session, *, company_id: uuid.UUID, requirement_id: uuid.UUID
) -> list[tuple[RequirementEvidence, CompanyDocument | None]]:
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    links = list(
        db.scalars(
            select(RequirementEvidence)
            .where(
                RequirementEvidence.requirement_id == req.id,
                RequirementEvidence.company_id == company_id,
            )
            .order_by(RequirementEvidence.created_at.desc())
        )
    )
    results: list[tuple[RequirementEvidence, CompanyDocument | None]] = []
    for link in links:
        doc = None
        if link.company_document_id is not None:
            doc = db.scalar(
                select(CompanyDocument).where(
                    CompanyDocument.id == link.company_document_id,
                    CompanyDocument.company_id == company_id,
                    CompanyDocument.processing_status != "deleted",
                )
            )
        results.append((link, doc))
    return results


def get_candidate_evidence_for_requirement(
    db: Session, *, company_id: uuid.UUID, requirement_id: uuid.UUID
) -> list[CandidateEvidenceMatch]:
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=req.tender_id)
    return find_candidate_evidence(db, company_id=company_id, requirement=req, tender=tender)


def attach_evidence_to_requirement(
    db: Session,
    *,
    company_id: uuid.UUID,
    requirement_id: uuid.UUID,
    company_document_id: uuid.UUID,
    reviewer_id: uuid.UUID,
    rationale: str | None = None,
) -> RequirementEvidence:
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    _assert_tender_mutable(db, company_id, req.tender_id)
    doc = get_company_document_for_tenant(
        db, company_id=company_id, document_id=company_document_id
    )

    existing = db.scalar(
        select(RequirementEvidence).where(
            RequirementEvidence.requirement_id == req.id,
            RequirementEvidence.company_document_id == doc.id,
        )
    )
    if existing is not None:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="EVIDENCE_ALREADY_LINKED",
            message="This company document is already linked to the requirement.",
        )

    now = datetime.now(UTC)
    link = RequirementEvidence(
        requirement_id=req.id,
        company_id=company_id,
        company_document_id=doc.id,
        link_source="Manual",
        review_status="Needs Verification",
        rationale=rationale.strip() if rationale else None,
        reviewed_by=reviewer_id,
        reviewed_at=now,
    )
    db.add(link)

    comp = db.scalar(
        select(ComplianceResult).where(
            ComplianceResult.requirement_id == req.id,
            ComplianceResult.company_id == company_id,
        )
    )
    prev_status = comp.status if comp else None
    if comp is None:
        comp = ComplianceResult(
            requirement_id=req.id,
            company_id=company_id,
            status="Needs Verification",
            verification_reason="Evidence attached; awaiting human suitability acceptance.",
            reviewer_id=reviewer_id,
            reviewed_at=now,
        )
        db.add(comp)

    db.add(
        ComplianceAuditHistory(
            company_id=company_id,
            tender_id=req.tender_id,
            requirement_id=req.id,
            previous_status=prev_status,
            new_status=comp.status,
            reviewer_id=reviewer_id,
            reason_or_note=rationale.strip() if rationale else "Evidence document attached.",
            evidence_change_summary=f"Attached document '{doc.filename}' ({doc.id})",
        )
    )
    db.commit()
    db.refresh(link)
    return link


def remove_evidence_link(
    db: Session,
    *,
    company_id: uuid.UUID,
    requirement_id: uuid.UUID,
    link_id: uuid.UUID,
    reviewer_id: uuid.UUID,
) -> None:
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    _assert_tender_mutable(db, company_id, req.tender_id)
    link = db.scalar(
        select(RequirementEvidence).where(
            RequirementEvidence.id == link_id,
            RequirementEvidence.requirement_id == req.id,
            RequirementEvidence.company_id == company_id,
        )
    )
    if link is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="EVIDENCE_LINK_NOT_FOUND",
            message="Evidence link not found.",
        )

    comp = db.scalar(
        select(ComplianceResult).where(
            ComplianceResult.requirement_id == req.id,
            ComplianceResult.company_id == company_id,
        )
    )
    prev_status = comp.status if comp else None
    new_status = prev_status or "Needs Verification"
    if comp is not None and comp.status == "Matched":
        remaining = list(
            db.scalars(
                select(RequirementEvidence).where(
                    RequirementEvidence.requirement_id == req.id,
                    RequirementEvidence.id != link.id,
                )
            )
        )
        if not remaining:
            comp.status = "Needs Verification"
            comp.verification_reason = "Previously matched evidence was removed."
            new_status = "Needs Verification"

    db.add(
        ComplianceAuditHistory(
            company_id=company_id,
            tender_id=req.tender_id,
            requirement_id=req.id,
            previous_status=prev_status,
            new_status=new_status,
            reviewer_id=reviewer_id,
            reason_or_note="Evidence link removed.",
            evidence_change_summary=f"Removed evidence link {link.id}",
        )
    )
    db.delete(link)
    db.commit()


def assess_requirement_compliance(
    db: Session,
    *,
    company_id: uuid.UUID,
    requirement_id: uuid.UUID,
    reviewer_id: uuid.UUID,
    payload: ComplianceAssessmentUpdateRequest,
) -> ComplianceResult:
    """Record a human compliance decision and append an immutable audit log."""
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    _assert_tender_mutable(db, company_id, req.tender_id)

    links = list(
        db.scalars(
            select(RequirementEvidence).where(
                RequirementEvidence.requirement_id == req.id,
                RequirementEvidence.company_id == company_id,
            )
        )
    )

    # Enforce BR-004: Matched requires linked active evidence & reviewer rationale/note
    if payload.status == "Matched":
        active_doc_ids = [
            lnk.company_document_id for lnk in links if lnk.company_document_id is not None
        ]
        active_docs = (
            list(
                db.scalars(
                    select(CompanyDocument).where(
                        CompanyDocument.id.in_(active_doc_ids),
                        CompanyDocument.company_id == company_id,
                        CompanyDocument.processing_status != "deleted",
                    )
                )
            )
            if active_doc_ids
            else []
        )
        if not active_docs:
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="EVIDENCE_REQUIRED_FOR_MATCH",
                message=(
                    "Cannot mark Matched without at least one active linked company evidence "
                    "document."
                ),
            )
        if not (payload.reviewer_notes and payload.reviewer_notes.strip()):
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="REVIEWER_NOTES_REQUIRED",
                message="Reviewer notes explaining evidence suitability are required for Matched.",
            )

    if payload.status == "Gap Identified" and not (
        (payload.gap_reason and payload.gap_reason.strip())
        or (payload.reviewer_notes and payload.reviewer_notes.strip())
    ):
        raise AppError(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="GAP_REASON_REQUIRED",
            message="Provide a gap reason or reviewer note when marking Gap Identified.",
        )

    now = datetime.now(UTC)
    comp = db.scalar(
        select(ComplianceResult).where(
            ComplianceResult.requirement_id == req.id,
            ComplianceResult.company_id == company_id,
        )
    )
    prev_status = comp.status if comp else None

    if comp is None:
        comp = ComplianceResult(
            requirement_id=req.id,
            company_id=company_id,
            status=payload.status,
            explanation=payload.explanation,
            reviewer_notes=payload.reviewer_notes,
            gap_reason=payload.gap_reason,
            verification_reason=payload.verification_reason,
            reviewer_id=reviewer_id,
            reviewed_at=now,
        )
        db.add(comp)
    else:
        comp.status = payload.status
        comp.explanation = payload.explanation
        comp.reviewer_notes = payload.reviewer_notes
        comp.gap_reason = payload.gap_reason
        comp.verification_reason = payload.verification_reason
        comp.reviewer_id = reviewer_id
        comp.reviewed_at = now

    for lnk in links:
        lnk.review_status = payload.status
        lnk.reviewed_by = reviewer_id
        lnk.reviewed_at = now

    note = payload.reviewer_notes or payload.gap_reason or payload.verification_reason
    db.add(
        ComplianceAuditHistory(
            company_id=company_id,
            tender_id=req.tender_id,
            requirement_id=req.id,
            previous_status=prev_status,
            new_status=payload.status,
            reviewer_id=reviewer_id,
            reason_or_note=note,
            evidence_change_summary=f"Linked evidence count: {len(links)}",
        )
    )
    db.commit()
    db.refresh(comp)
    return comp


def list_requirement_audit_history(
    db: Session, *, company_id: uuid.UUID, requirement_id: uuid.UUID
) -> list[ComplianceAuditHistory]:
    req = get_requirement_for_tenant(db, company_id=company_id, requirement_id=requirement_id)
    return list(
        db.scalars(
            select(ComplianceAuditHistory)
            .where(
                ComplianceAuditHistory.requirement_id == req.id,
                ComplianceAuditHistory.company_id == company_id,
            )
            .order_by(ComplianceAuditHistory.created_at.desc())
        )
    )


def get_tender_compliance_overview(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> dict:
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    reqs = list(
        db.scalars(
            select(TenderRequirement)
            .where(
                TenderRequirement.tender_id == tender.id,
                TenderRequirement.company_id == company_id,
                TenderRequirement.review_status != "Rejected",
            )
            .order_by(
                TenderRequirement.page_no.asc().nulls_last(),
                TenderRequirement.created_at.asc(),
            )
        )
    )

    req_ids = [r.id for r in reqs]
    comp_by_req: dict[uuid.UUID, ComplianceResult] = {}
    ev_count_by_req: dict[uuid.UUID, int] = {rid: 0 for rid in req_ids}

    if req_ids:
        for c in db.scalars(
            select(ComplianceResult).where(
                ComplianceResult.requirement_id.in_(req_ids),
                ComplianceResult.company_id == company_id,
            )
        ):
            comp_by_req[c.requirement_id] = c

        for ev in db.scalars(
            select(RequirementEvidence).where(
                RequirementEvidence.requirement_id.in_(req_ids),
                RequirementEvidence.company_id == company_id,
            )
        ):
            ev_count_by_req[ev.requirement_id] = ev_count_by_req.get(ev.requirement_id, 0) + 1

    matched = 0
    gaps = 0
    needs_verif = 0
    not_assessed = 0
    items = []

    for r in reqs:
        c = comp_by_req.get(r.id)
        if c is None:
            not_assessed += 1
        elif c.status == "Matched":
            matched += 1
        elif c.status == "Gap Identified":
            gaps += 1
        else:
            needs_verif += 1

        items.append(
            {
                "requirement_id": r.id,
                "category": r.category,
                "requirement_text": r.requirement_text,
                "mandatory": r.mandatory,
                "page_no": r.page_no,
                "source_quote": r.source_quote,
                "review_status": r.review_status,
                "evidence_count": ev_count_by_req.get(r.id, 0),
                "compliance_status": c.status if c else None,
                "reviewer_notes": c.reviewer_notes if c else None,
                "reviewed_at": c.reviewed_at if c else None,
            }
        )

    total = len(reqs)
    completeness_pct = round((matched / total) * 100, 1) if total > 0 else 0.0

    return {
        "tender_id": tender.id,
        "total_requirements": total,
        "matched_count": matched,
        "gap_identified_count": gaps,
        "needs_verification_count": needs_verif,
        "not_assessed_count": not_assessed,
        "workflow_completeness_pct": completeness_pct,
        "advisory_disclaimer": ADVISORY_DISCLAIMER,
        "items": items,
    }


def update_company_document_validity(
    db: Session,
    *,
    company_id: uuid.UUID,
    document_id: uuid.UUID,
    reviewer_id: uuid.UUID,
    payload: CompanyDocumentValidityUpdate,
) -> CompanyDocument:
    """Update validity metadata and distinguish user-supplied vs reviewer-verified expiry."""
    doc = get_company_document_for_tenant(
        db, company_id=company_id, document_id=document_id
    )
    eff_issue = payload.issue_date if payload.issue_date is not None else doc.issue_date
    eff_expiry = payload.expiry_date if payload.expiry_date is not None else doc.expiry_date
    if eff_issue and eff_expiry and eff_expiry < eff_issue:
        raise AppError(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="INVALID_DATES",
            message="Expiry date cannot be earlier than issue date.",
        )

    if payload.issue_date is not None:
        doc.issue_date = payload.issue_date
    if payload.expiry_date is not None:
        doc.expiry_date = payload.expiry_date
    if payload.issuing_authority is not None:
        doc.issuing_authority = payload.issuing_authority.strip() or None
    if payload.document_reference_no is not None:
        doc.document_reference_no = payload.document_reference_no.strip() or None
    if payload.verification_notes is not None:
        doc.verification_notes = payload.verification_notes

    if payload.confirm_expiry_verified:
        doc.expiry_date_source = "reviewer_verified"
        doc.expiry_verified_by = reviewer_id
        doc.expiry_verified_at = datetime.now(UTC)
    elif payload.expiry_date is not None:
        doc.expiry_date_source = "user_supplied"

    if payload.status is not None:
        doc.status = payload.status
        doc.reviewed_by = reviewer_id
        doc.reviewed_at = datetime.now(UTC)

    db.commit()
    db.refresh(doc)
    return doc

