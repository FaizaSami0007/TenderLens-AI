"""Deterministic proposal drafting, compliance response matrix, and immutable versioning."""

import uuid
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.company import Company
from app.models.company_document import CompanyDocument
from app.models.company_project import CompanyProject
from app.models.compliance_result import ComplianceResult
from app.models.proposal_compliance_response import ProposalComplianceResponse
from app.models.proposal_draft import ProposalDraft
from app.models.proposal_section import ProposalSection
from app.models.requirement_evidence import RequirementEvidence
from app.models.tender import Tender
from app.models.tender_requirement import TenderRequirement
from app.services.company_service import get_company_for_tenant
from app.services.tenders.tender_service import get_tender_for_tenant

ADVISORY_DISCLAIMER = (
    "Decision-support & proposal-preparation draft only. Does not certify legal eligibility, "
    "official procurement compliance, bid submission, or tender-winning probability."
)

SECTION_DEFINITIONS: list[tuple[str, str, int]] = [
    ("cover_page", "1. Cover Page & Tender Identification", 1),
    ("executive_summary", "2. Executive Summary", 2),
    ("company_profile", "3. Company Profile", 3),
    ("understanding", "4. Understanding of the Requirement", 4),
    ("technical_approach", "5. Technical Approach & Methodology", 5),
    ("scope_deliverables", "6. Scope of Work & Deliverables", 6),
    ("project_plan", "7. Project Plan & Timeline", 7),
    ("company_experience", "8. Relevant Company Experience", 8),
    ("team_qualifications", "9. Team Composition & Qualifications", 9),
    ("compliance_response", "10. Compliance Response Summary", 10),
    ("supporting_evidence", "11. Supporting Evidence & Attachments", 11),
    ("assumptions_exclusions", "12. Assumptions, Exclusions & Dependencies", 12),
    ("declarations", "13. Required Declarations & Signatures (Placeholders)", 13),
]

ALLOWED_SECTION_STATES = {
    "Not Started",
    "Draft",
    "Needs Information",
    "Ready for Review",
    "Reviewed",
}


def _missing_profile_fields(company: Company) -> list[str]:
    missing: list[str] = []
    if not company.registration_no:
        missing.append("Company registration number")
    if not company.tax_no:
        missing.append("Tax / NTN number")
    if not company.address:
        missing.append("Registered business address")
    if not company.contact_email:
        missing.append("Official contact email")
    if not company.services:
        missing.append("Core services description")
    if not company.team_summary:
        missing.append("Team summary & qualifications")
    return missing


def _build_section_template(
    section_key: str,
    *,
    company: Company,
    tender: Tender,
    projects: list[CompanyProject],
    docs: list[CompanyDocument],
    reqs: list[TenderRequirement],
    comp_by_req: dict[uuid.UUID, ComplianceResult],
    ev_by_req: dict[uuid.UUID, list[RequirementEvidence]],
) -> tuple[str, list[dict], list[str]]:
    """Generate strictly factual deterministic content, provenance, and missing-info items."""
    prov: list[dict] = []
    missing: list[str] = []

    if section_key == "cover_page":
        ref = tender.reference_no or "[Tender reference number — required information not provided]"
        if not tender.reference_no:
            missing.append("Tender reference number")
        reg = (
            company.registration_no
            or "[Company registration number — required information not provided]"
        )
        if not company.registration_no:
            missing.append("Company registration number")
        deadline = (
            tender.submission_deadline.isoformat()
            if tender.submission_deadline
            else "[Submission deadline — required information not provided]"
        )
        email_val = (
            company.contact_email or "[Contact email — required information not provided]"
        )
        content = (
            f"PROPOSAL SUBMISSION DRAFT\n"
            f"Tender Title: {tender.title}\n"
            f"Reference No: {ref}\n"
            f"Procuring Authority: {tender.authority} ({tender.jurisdiction})\n"
            f"Submission Deadline: {deadline}\n\n"
            f"Submitted By: {company.name}\n"
            f"Registration No: {reg}\n"
            f"Contact Email: {email_val}"
        )
        prov.append(
            {
                "source_type": "tender",
                "source_record_id": str(tender.id),
                "verification_state": "user_supplied",
                "origin": "template_derived",
            }
        )
        return content, prov, missing

    if section_key == "executive_summary":
        services = (
            company.services or "[Core services overview — required information not provided]"
        )
        if not company.services:
            missing.append("Company core services overview")
        missing.append("Bid-specific executive value proposition")
        content = (
            f"{company.name} presents this draft response to {tender.title} "
            f"issued by {tender.authority} ({tender.jurisdiction}).\n\n"
            f"Company Capabilities: {services}\n\n"
            f"[Executive summary tailored to tender objectives — required information not provided]"
        )
        prov.append(
            {
                "source_type": "company_profile",
                "source_record_id": str(company.id),
                "verification_state": "user_supplied",
                "origin": "template_derived",
            }
        )
        return content, prov, missing

    if section_key == "company_profile":
        for fld in _missing_profile_fields(company):
            if fld != "Team summary & qualifications":
                missing.append(fld)
        ind_val = company.industry or "[Industry — required information not provided]"
        reg_val = (
            company.registration_no
            or "[Company registration number — required information not provided]"
        )
        tax_val = company.tax_no or "[Tax / NTN number — required information not provided]"
        addr_val = company.address or "[Registered address — required information not provided]"
        mail_val = company.contact_email or "[Contact email — required information not provided]"
        svc_val = company.services or "[Core services — required information not provided]"
        content = (
            f"Legal Name: {company.name}\n"
            f"Industry: {ind_val}\n"
            f"Registration No: {reg_val}\n"
            f"Tax / NTN No: {tax_val}\n"
            f"Address: {addr_val}\n"
            f"Contact Email: {mail_val}\n"
            f"Services: {svc_val}"
        )
        prov.append(
            {
                "source_type": "company_profile",
                "source_record_id": str(company.id),
                "verification_state": "user_supplied",
                "origin": "template_derived",
            }
        )
        return content, prov, missing

    if section_key == "understanding":
        if not reqs:
            missing.append("Extracted and reviewed tender requirements")
            desc = tender.description or "[Tender description — required information not provided]"
            content = (
                f"Tender Scope Summary: {desc}\n\n"
                "[Extracted requirements — required information not provided]"
            )
        else:
            lines = [f"Identified {len(reqs)} tender requirement(s) for {tender.title}:"]
            for r in reqs[:10]:
                lines.append(
                    f"- [{r.category}] (Page {r.page_no or 'N/A'}, {r.review_status}): "
                    f"{r.requirement_text}"
                )
                prov.append(
                    {
                        "source_type": "tender_requirement",
                        "source_record_id": str(r.id),
                        "source_document_id": str(r.source_document_id)
                        if r.source_document_id
                        else None,
                        "page_no": r.page_no,
                        "verification_state": r.review_status,
                        "origin": "template_derived",
                    }
                )
            content = "\n".join(lines)
        return content, prov, missing

    if section_key == "technical_approach":
        tech_reqs = [r for r in reqs if r.category in {"technical", "scope", "evaluation"}]
        missing.append("Tender-specific technical architecture & implementation methodology")
        lines = [
            "Proposed Technical Approach Outline:",
            "1. Solution Architecture & Standards Alignment",
            "2. Quality Assurance, Security & Testing Controls",
            "3. Knowledge Transfer & Handover",
            "",
        ]
        if tech_reqs:
            lines.append("Referenced Technical Requirements:")
            for r in tech_reqs[:8]:
                lines.append(f"- (Page {r.page_no or 'N/A'}): {r.requirement_text}")
                prov.append(
                    {
                        "source_type": "tender_requirement",
                        "source_record_id": str(r.id),
                        "page_no": r.page_no,
                        "verification_state": r.review_status,
                        "origin": "template_derived",
                    }
                )
        lines.append("\n[Detailed technical methodology — required information not provided]")
        return "\n".join(lines), prov, missing

    if section_key == "scope_deliverables":
        scope_reqs = [r for r in reqs if r.category in {"scope", "technical", "submission"}]
        if not scope_reqs:
            missing.append("Tender-specific deliverables breakdown")
            content = "[Scope of work & deliverables matrix — required information not provided]"
        else:
            lines = ["Scope & Deliverable References:"]
            for r in scope_reqs[:10]:
                lines.append(f"- (Page {r.page_no or 'N/A'}): {r.requirement_text}")
                prov.append(
                    {
                        "source_type": "tender_requirement",
                        "source_record_id": str(r.id),
                        "page_no": r.page_no,
                        "verification_state": r.review_status,
                        "origin": "template_derived",
                    }
                )
            lines.append("\n[Deliverable acceptance schedule — required information not provided]")
            missing.append("Deliverable acceptance schedule")
            content = "\n".join(lines)
        return content, prov, missing

    if section_key == "project_plan":
        missing.append("Project milestone dates and work breakdown schedule")
        deadline = (
            tender.submission_deadline.isoformat()
            if tender.submission_deadline
            else "[Submission deadline — required information not provided]"
        )
        content = (
            f"Tender Submission Target: {deadline}\n\n"
            "[Project phases, milestones, and delivery timeline — "
            "required information not provided]"
        )
        return content, prov, missing

    if section_key == "company_experience":
        if not projects:
            missing.append("Verified company project/experience records")
            content = "[Relevant company project experience — required information not provided]"
        else:
            lines = ["Recorded Company Experience (from Company Projects):"]
            for p in projects:
                val = f"{p.currency or ''} {p.value_amount}".strip() if p.value_amount else "N/A"
                comp_dt = p.completion_date.isoformat() if p.completion_date else "N/A"
                lines.append(
                    f"- {p.title} | Client: {p.client or 'N/A'} | Value: {val} | "
                    f"Completed: {comp_dt}\n  {p.description}"
                )
                prov.append(
                    {
                        "source_type": "company_project",
                        "source_record_id": str(p.id),
                        "verification_state": "user_supplied",
                        "origin": "template_derived",
                    }
                )
            content = "\n".join(lines)
        return content, prov, missing

    if section_key == "team_qualifications":
        if not company.team_summary:
            missing.append("Team summary and key personnel qualifications")
            content = "[Team composition & CV summaries — required information not provided]"
        else:
            content = (
                f"Company Team Summary:\n{company.team_summary}\n\n"
                "[Named key personnel roles for this tender — required information not provided]"
            )
            missing.append("Named key personnel assignments for this tender")
            prov.append(
                {
                    "source_type": "company_profile",
                    "source_record_id": str(company.id),
                    "verification_state": "user_supplied",
                    "origin": "template_derived",
                }
            )
        return content, prov, missing

    if section_key == "compliance_response":
        matched = sum(
            1 for r in reqs if comp_by_req.get(r.id) and comp_by_req[r.id].status == "Matched"
        )
        gaps = sum(
            1
            for r in reqs
            if comp_by_req.get(r.id) and comp_by_req[r.id].status == "Gap Identified"
        )
        needs_v = len(reqs) - matched
        if gaps > 0 or needs_v > 0 or not reqs:
            missing.append("Unresolved compliance gaps or unverified requirements")
        content = (
            f"Human-Reviewed Compliance Summary (Advisory):\n"
            f"- Total Active Requirements: {len(reqs)}\n"
            f"- Matched (Human-Reviewed): {matched}\n"
            f"- Gap Identified: {gaps}\n"
            f"- Needs Verification / Not Assessed: {needs_v}\n\n"
            "See the Compliance Response Matrix tab for requirement-by-requirement draft responses."
        )
        return content, prov, missing

    if section_key == "supporting_evidence":
        linked_doc_ids = {
            ev.company_document_id
            for evs in ev_by_req.values()
            for ev in evs
            if ev.company_document_id is not None
        }
        if not docs and not linked_doc_ids:
            missing.append("Company evidence documents")
            content = "[Supporting evidence attachments — required information not provided]"
        else:
            lines = ["Available Company Evidence Documents:"]
            for d in docs:
                tag = "Linked to requirement(s)" if d.id in linked_doc_ids else "In library"
                exp = (
                    f" | Expiry: {d.expiry_date} ({d.expiry_date_source})" if d.expiry_date else ""
                )
                lines.append(f"- {d.filename} [{d.document_type} | {d.status}{exp}] — {tag}")
                prov.append(
                    {
                        "source_type": "company_document",
                        "source_record_id": str(d.id),
                        "source_document_id": str(d.id),
                        "verification_state": d.status,
                        "origin": "template_derived",
                    }
                )
            content = "\n".join(lines)
        return content, prov, missing

    if section_key == "assumptions_exclusions":
        missing.append("Tender-specific commercial and technical assumptions")
        content = (
            "Standard Assumptions & Dependencies:\n"
            "- Client will provide timely access to required environments and stakeholders.\n"
            "- Scope is limited to requirements documented in the official tender notice.\n\n"
            "[Tender-specific exclusions — required information not provided]"
        )
        return content, prov, missing

    # declarations
    missing.append("Authorized signatory name, title, date, and official stamp")
    content = (
        f"DECLARATION PLACEHOLDER (DOES NOT CONSTITUTE SIGNATURE)\n"
        f"Authority: {tender.authority} ({tender.jurisdiction})\n"
        f"Company: {company.name}\n"
        f"Authorized Signatory: [Full Name & Designation — required information not provided]\n"
        f"Date & Stamp: [Signature Date — required information not provided]"
    )
    return content, prov, missing


class ProposalService:
    """Service layer for proposal initialization, drafting, matrix, versioning, and readiness."""

    @staticmethod
    def _load_context(db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID) -> dict:
        tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        company = get_company_for_tenant(db, company_id)
        projects = list(
            db.scalars(
                select(CompanyProject)
                .where(CompanyProject.company_id == company_id)
                .order_by(CompanyProject.completion_date.desc().nulls_last())
            )
        )
        docs = list(
            db.scalars(
                select(CompanyDocument)
                .where(
                    CompanyDocument.company_id == company_id,
                    CompanyDocument.processing_status != "deleted",
                )
                .order_by(CompanyDocument.created_at.desc())
            )
        )
        reqs = list(
            db.scalars(
                select(TenderRequirement)
                .where(
                    TenderRequirement.tender_id == tender.id,
                    TenderRequirement.company_id == company_id,
                    TenderRequirement.review_status != "Rejected",
                )
                .order_by(TenderRequirement.page_no.asc().nulls_last())
            )
        )
        req_ids = [r.id for r in reqs]
        comp_by_req: dict[uuid.UUID, ComplianceResult] = {}
        ev_by_req: dict[uuid.UUID, list[RequirementEvidence]] = {rid: [] for rid in req_ids}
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
                ev_by_req.setdefault(ev.requirement_id, []).append(ev)

        return {
            "tender": tender,
            "company": company,
            "projects": projects,
            "docs": docs,
            "reqs": reqs,
            "comp_by_req": comp_by_req,
            "ev_by_req": ev_by_req,
        }

    @staticmethod
    def initialize_or_get(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> list[ProposalSection]:
        ctx = ProposalService._load_context(db, company_id=company_id, tender_id=tender_id)
        existing = list(
            db.scalars(
                select(ProposalSection)
                .where(
                    ProposalSection.tender_id == tender_id,
                    ProposalSection.company_id == company_id,
                )
                .order_by(ProposalSection.order_index.asc())
            )
        )
        if not existing:
            for key, title, idx in SECTION_DEFINITIONS:
                content, prov, missing = _build_section_template(
                    key,
                    company=ctx["company"],
                    tender=ctx["tender"],
                    projects=ctx["projects"],
                    docs=ctx["docs"],
                    reqs=ctx["reqs"],
                    comp_by_req=ctx["comp_by_req"],
                    ev_by_req=ctx["ev_by_req"],
                )
                state = "Needs Information" if missing else "Draft"
                sec = ProposalSection(
                    tender_id=tender_id,
                    company_id=company_id,
                    section_key=key,
                    title=title,
                    order_index=idx,
                    content=content,
                    state=state,
                    provenance_json=prov,
                    missing_items_json=missing,
                    edit_version=1,
                    updated_by=user_id,
                )
                db.add(sec)
            db.flush()

            has_draft = db.scalar(
                select(ProposalDraft.id)
                .where(
                    ProposalDraft.tender_id == tender_id,
                    ProposalDraft.company_id == company_id,
                )
                .limit(1)
            )
            if has_draft is None:
                ProposalService.create_version_snapshot(
                    db,
                    company_id=company_id,
                    tender_id=tender_id,
                    user_id=user_id,
                    title=f"{ctx['tender'].title} — Proposal Draft",
                    version_note="Initial deterministic draft",
                    commit=False,
                )
            db.commit()
            existing = list(
                db.scalars(
                    select(ProposalSection)
                    .where(
                        ProposalSection.tender_id == tender_id,
                        ProposalSection.company_id == company_id,
                    )
                    .order_by(ProposalSection.order_index.asc())
                )
            )
        return existing

    @staticmethod
    def populate_templates(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        user_id: uuid.UUID,
        section_keys: list[str] | None = None,
    ) -> list[ProposalSection]:
        sections = ProposalService.initialize_or_get(
            db, company_id=company_id, tender_id=tender_id, user_id=user_id
        )
        ctx = ProposalService._load_context(db, company_id=company_id, tender_id=tender_id)
        target_keys = set(section_keys) if section_keys else {s.section_key for s in sections}

        for sec in sections:
            if sec.section_key not in target_keys:
                continue
            content, prov, missing = _build_section_template(
                sec.section_key,
                company=ctx["company"],
                tender=ctx["tender"],
                projects=ctx["projects"],
                docs=ctx["docs"],
                reqs=ctx["reqs"],
                comp_by_req=ctx["comp_by_req"],
                ev_by_req=ctx["ev_by_req"],
            )
            sec.content = content
            sec.provenance_json = prov
            sec.missing_items_json = missing
            sec.state = "Needs Information" if missing else "Draft"
            sec.reviewed_by = None
            sec.reviewed_at = None
            sec.edit_version += 1
            sec.updated_by = user_id

        db.commit()
        for sec in sections:
            db.refresh(sec)
        return sections

    @staticmethod
    def update_section(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        section_key: str,
        user_id: uuid.UUID,
        role: str,
        content: str | None = None,
        state: str | None = None,
        expected_edit_version: int | None = None,
    ) -> ProposalSection:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        sec = db.scalar(
            select(ProposalSection).where(
                ProposalSection.tender_id == tender_id,
                ProposalSection.company_id == company_id,
                ProposalSection.section_key == section_key,
            )
        )
        if sec is None:
            raise AppError(
                status_code=status.HTTP_404_NOT_FOUND,
                code="PROPOSAL_SECTION_NOT_FOUND",
                message="Proposal section not found.",
            )

        if expected_edit_version is not None and sec.edit_version != expected_edit_version:
            raise AppError(
                status_code=status.HTTP_409_CONFLICT,
                code="EDIT_CONFLICT",
                message="Section was modified by another request. Refresh before saving.",
            )

        new_content = sec.content if content is None else content
        if state is not None:
            if state not in ALLOWED_SECTION_STATES:
                raise AppError(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    code="INVALID_SECTION_STATE",
                    message=f"Unsupported section state: {state}",
                )
            if state == "Reviewed":
                if role not in {"Company Admin", "Tender Officer", "Reviewer"}:
                    raise AppError(
                        status_code=status.HTTP_403_FORBIDDEN,
                        code="INSUFFICIENT_ROLE",
                        message="Only authorized reviewers can mark a section Reviewed.",
                    )
                if not new_content.strip() or "required information not provided" in new_content:
                    raise AppError(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        code="REVIEW_PREREQUISITES_NOT_MET",
                        message=(
                            "Cannot mark section Reviewed while content is empty or contains "
                            "unresolved required-information placeholders."
                        ),
                    )
                sec.reviewed_by = user_id
                sec.reviewed_at = datetime.now(UTC)
            else:
                sec.reviewed_by = None
                sec.reviewed_at = None
            sec.state = state

        if content is not None and content != sec.content:
            sec.content = content
            prov = list(sec.provenance_json or [])
            if not any(p.get("origin") == "user_authored" for p in prov):
                prov.append(
                    {
                        "source_type": "user_edit",
                        "source_record_id": str(user_id),
                        "verification_state": "user_authored",
                        "origin": "user_authored",
                    }
                )
            sec.provenance_json = prov
            if "required information not provided" not in content:
                sec.missing_items_json = []

        sec.edit_version += 1
        sec.updated_by = user_id
        db.commit()
        db.refresh(sec)
        return sec

    @staticmethod
    def get_compliance_matrix(
        db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
    ) -> list[dict]:
        ctx = ProposalService._load_context(db, company_id=company_id, tender_id=tender_id)
        doc_names = {d.id: d.filename for d in ctx["docs"]}
        responses = {
            r.requirement_id: r
            for r in db.scalars(
                select(ProposalComplianceResponse).where(
                    ProposalComplianceResponse.tender_id == tender_id,
                    ProposalComplianceResponse.company_id == company_id,
                )
            )
        }

        items: list[dict] = []
        for req in ctx["reqs"]:
            comp = ctx["comp_by_req"].get(req.id)
            evs = ctx["ev_by_req"].get(req.id, [])
            resp = responses.get(req.id)
            items.append(
                {
                    "requirement_id": req.id,
                    "category": req.category,
                    "requirement_text": req.requirement_text,
                    "mandatory": req.mandatory,
                    "page_no": req.page_no,
                    "compliance_status": comp.status if comp else None,
                    "reviewer_notes": comp.reviewer_notes if comp else None,
                    "verification_reason": comp.verification_reason if comp else None,
                    "gap_reason": comp.gap_reason if comp else None,
                    "linked_evidence_filenames": [
                        doc_names.get(e.company_document_id, "Company Document")
                        for e in evs
                        if e.company_document_id is not None
                    ],
                    "response_text": resp.response_text if resp else "",
                    "review_state": resp.review_state if resp else "Not Started",
                    "updated_at": resp.updated_at if resp else None,
                }
            )
        return items

    @staticmethod
    def update_compliance_response(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        requirement_id: uuid.UUID,
        user_id: uuid.UUID,
        response_text: str,
        review_state: str,
    ) -> ProposalComplianceResponse:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        req = db.scalar(
            select(TenderRequirement).where(
                TenderRequirement.id == requirement_id,
                TenderRequirement.tender_id == tender_id,
                TenderRequirement.company_id == company_id,
            )
        )
        if req is None:
            raise AppError(
                status_code=status.HTTP_404_NOT_FOUND,
                code="REQUIREMENT_NOT_FOUND",
                message="Requirement not found for this tender.",
            )
        if review_state not in ALLOWED_SECTION_STATES:
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="INVALID_REVIEW_STATE",
                message=f"Unsupported review state: {review_state}",
            )
        if review_state == "Reviewed" and not response_text.strip():
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="REVIEW_PREREQUISITES_NOT_MET",
                message="Response text cannot be empty when marking Reviewed.",
            )

        row = db.scalar(
            select(ProposalComplianceResponse).where(
                ProposalComplianceResponse.tender_id == tender_id,
                ProposalComplianceResponse.requirement_id == requirement_id,
            )
        )
        now = datetime.now(UTC)
        if row is None:
            row = ProposalComplianceResponse(
                tender_id=tender_id,
                company_id=company_id,
                requirement_id=requirement_id,
                response_text=response_text,
                review_state=review_state,
                updated_by=user_id,
                reviewed_by=user_id if review_state == "Reviewed" else None,
                reviewed_at=now if review_state == "Reviewed" else None,
            )
            db.add(row)
        else:
            row.response_text = response_text
            row.review_state = review_state
            row.updated_by = user_id
            row.reviewed_by = user_id if review_state == "Reviewed" else None
            row.reviewed_at = now if review_state == "Reviewed" else None

        db.commit()
        db.refresh(row)
        return row

    @staticmethod
    def create_version_snapshot(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        user_id: uuid.UUID,
        title: str | None = None,
        version_note: str | None = None,
        commit: bool = True,
    ) -> ProposalDraft:
        tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        max_ver = db.scalar(
            select(func.max(ProposalDraft.version)).where(ProposalDraft.tender_id == tender_id)
        )
        next_ver = (max_ver or 0) + 1

        sections = list(
            db.scalars(
                select(ProposalSection)
                .where(
                    ProposalSection.tender_id == tender_id,
                    ProposalSection.company_id == company_id,
                )
                .order_by(ProposalSection.order_index.asc())
            )
        )
        matrix = ProposalService.get_compliance_matrix(
            db, company_id=company_id, tender_id=tender_id
        )

        snapshot = {
            "sections": [
                {
                    "section_key": s.section_key,
                    "title": s.title,
                    "order_index": s.order_index,
                    "content": s.content,
                    "state": s.state,
                    "provenance_json": s.provenance_json or [],
                    "missing_items_json": s.missing_items_json or [],
                }
                for s in sections
            ],
            "compliance_responses": [
                {
                    "requirement_id": str(item["requirement_id"]),
                    "response_text": item["response_text"],
                    "review_state": item["review_state"],
                }
                for item in matrix
            ],
        }

        draft = ProposalDraft(
            tender_id=tender_id,
            company_id=company_id,
            version=next_ver,
            title=(title or f"{tender.title} — Proposal Draft")[:255],
            status="Draft",
            version_note=version_note[:500] if version_note else None,
            content_json=snapshot,
            created_by=user_id,
        )
        db.add(draft)
        if commit:
            db.commit()
            db.refresh(draft)
        else:
            db.flush()
        return draft

    @staticmethod
    def list_versions(
        db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
    ) -> list[ProposalDraft]:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        return list(
            db.scalars(
                select(ProposalDraft)
                .where(
                    ProposalDraft.tender_id == tender_id,
                    ProposalDraft.company_id == company_id,
                    ProposalDraft.is_archived.is_(False),
                )
                .order_by(ProposalDraft.version.desc())
            )
        )

    @staticmethod
    def restore_version(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        version_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> ProposalDraft:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        target = db.scalar(
            select(ProposalDraft).where(
                ProposalDraft.id == version_id,
                ProposalDraft.tender_id == tender_id,
                ProposalDraft.company_id == company_id,
                ProposalDraft.is_archived.is_(False),
            )
        )
        if target is None:
            raise AppError(
                status_code=status.HTTP_404_NOT_FOUND,
                code="PROPOSAL_VERSION_NOT_FOUND",
                message="Proposal version not found.",
            )

        snap_sections = {s["section_key"]: s for s in target.content_json.get("sections", [])}
        sections = list(
            db.scalars(
                select(ProposalSection).where(
                    ProposalSection.tender_id == tender_id,
                    ProposalSection.company_id == company_id,
                )
            )
        )
        for sec in sections:
            saved = snap_sections.get(sec.section_key)
            if saved is not None:
                sec.content = saved.get("content", "")
                sec.state = saved.get("state", "Draft")
                sec.provenance_json = saved.get("provenance_json", [])
                sec.missing_items_json = saved.get("missing_items_json", [])
                sec.edit_version += 1
                sec.updated_by = user_id

        db.flush()
        restored = ProposalService.create_version_snapshot(
            db,
            company_id=company_id,
            tender_id=tender_id,
            user_id=user_id,
            title=target.title,
            version_note=f"Restored from version v{target.version}",
            commit=True,
        )
        return restored

    @staticmethod
    def get_readiness_summary(db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID) -> dict:
        ctx = ProposalService._load_context(db, company_id=company_id, tender_id=tender_id)
        sections = list(
            db.scalars(
                select(ProposalSection).where(
                    ProposalSection.tender_id == tender_id,
                    ProposalSection.company_id == company_id,
                )
            )
        )
        counts = {s: 0 for s in ALLOWED_SECTION_STATES}
        unresolved_placeholders = 0
        for sec in sections:
            counts[sec.state] = counts.get(sec.state, 0) + 1
            unresolved_placeholders += len(sec.missing_items_json or [])

        reqs = ctx["reqs"]
        ev_linked = sum(1 for r in reqs if ctx["ev_by_req"].get(r.id))
        needs_verif = sum(
            1
            for r in reqs
            if not ctx["comp_by_req"].get(r.id) or ctx["comp_by_req"][r.id].status != "Matched"
        )

        return {
            "tender_id": tender_id,
            "total_sections": len(sections),
            "not_started_count": counts["Not Started"],
            "draft_count": counts["Draft"],
            "needs_information_count": counts["Needs Information"],
            "ready_for_review_count": counts["Ready for Review"],
            "reviewed_count": counts["Reviewed"],
            "total_requirements": len(reqs),
            "requirements_with_evidence": ev_linked,
            "requirements_needing_verification": needs_verif,
            "missing_company_fields": _missing_profile_fields(ctx["company"]),
            "unresolved_placeholders": unresolved_placeholders,
            "advisory_disclaimer": ADVISORY_DISCLAIMER,
        }
