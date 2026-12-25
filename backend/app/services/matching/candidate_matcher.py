"""Deterministic, explainable candidate evidence retrieval & ranking (non-AI)."""

import re
import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company_document import CompanyDocument
from app.models.document_page import DocumentPage
from app.models.tender import Tender
from app.models.tender_requirement import TenderRequirement

_STOPWORDS = {
    "must",
    "shall",
    "have",
    "with",
    "from",
    "that",
    "this",
    "will",
    "the",
    "and",
    "for",
    "are",
    "valid",
    "bidder",
    "company",
    "submit",
    "required",
    "document",
}

_CATEGORY_TYPE_AFFINITY: dict[str, set[str]] = {
    "eligibility": {"Registration", "Certificate", "Tax Filing"},
    "registration_legal": {"Registration", "Tax Filing", "Certificate"},
    "financial": {"Tax Filing", "Certificate"},
    "bid_security": {"Tax Filing", "Certificate"},
    "experience": {"Past Project", "Certificate"},
    "staffing": {"Staff CV", "Certificate"},
    "technical": {"Certificate", "Past Project", "Policy"},
    "document": {"Certificate", "Registration", "Tax Filing", "Policy"},
    "mandatory_forms": {"Certificate", "Registration", "Policy"},
}


@dataclass(frozen=True)
class CandidateEvidenceMatch:
    """Explainable candidate suggestion — never constitutes verified compliance."""

    company_document_id: uuid.UUID
    filename: str
    document_type: str
    status: str
    processing_status: str
    relevance_score: int
    matched_signals: list[str]
    matched_pages: list[int]
    expiry_date: date | None
    expiry_date_source: str
    expiry_warning: str | None
    notice: str


def _extract_keywords(text: str) -> set[str]:
    tokens = re.findall(r"[a-z0-9]{3,}", text.lower())
    return {t for t in tokens if t not in _STOPWORDS}


def find_candidate_evidence(
    db: Session,
    *,
    company_id: uuid.UUID,
    requirement: TenderRequirement,
    tender: Tender,
) -> list[CandidateEvidenceMatch]:
    """Deterministically rank company documents as candidate evidence for review."""
    docs = list(
        db.scalars(
            select(CompanyDocument).where(
                CompanyDocument.company_id == company_id,
                CompanyDocument.processing_status != "deleted",
            )
        )
    )
    if not docs:
        return []

    req_keywords = _extract_keywords(
        f"{requirement.requirement_text} {requirement.category} {requirement.section_ref or ''}"
    )
    doc_ids = [d.id for d in docs]
    pages_by_doc: dict[uuid.UUID, list[DocumentPage]] = {did: [] for did in doc_ids}
    for p in db.scalars(
        select(DocumentPage)
        .where(
            DocumentPage.company_document_id.in_(doc_ids),
            DocumentPage.company_id == company_id,
            DocumentPage.extraction_status == "extracted",
        )
        .order_by(DocumentPage.page_no.asc())
    ):
        if p.company_document_id is not None:
            pages_by_doc[p.company_document_id].append(p)

    today = datetime.now(UTC).date()
    candidates: list[CandidateEvidenceMatch] = []

    for doc in docs:
        score = 0
        signals: list[str] = []
        matched_pages: list[int] = []

        preferred_types = _CATEGORY_TYPE_AFFINITY.get(requirement.category, set())
        if doc.document_type in preferred_types:
            score += 30
            signals.append(
                f"Document type '{doc.document_type}' aligns with {requirement.category}"
            )

        meta_tokens = _extract_keywords(
            f"{doc.filename} {doc.document_type} {doc.issuing_authority or ''}"
        )
        meta_overlap = sorted(req_keywords & meta_tokens)
        if meta_overlap:
            pts = min(25, len(meta_overlap) * 10)
            score += pts
            signals.append(f"Filename/metadata keywords: {', '.join(meta_overlap[:4])}")

        page_hits: set[str] = set()
        for page in pages_by_doc.get(doc.id, []):
            p_tokens = _extract_keywords(page.raw_text)
            overlap = req_keywords & p_tokens
            if overlap:
                matched_pages.append(page.page_no)
                page_hits.update(overlap)

        if page_hits:
            pts = min(35, len(page_hits) * 8)
            score += pts
            signals.append(
                f"Extracted text keywords ({', '.join(sorted(page_hits)[:4])}) "
                f"on page(s) {', '.join(str(p) for p in matched_pages[:5])}"
            )

        if doc.issuing_authority or doc.document_reference_no:
            score += 10
            signals.append("Issuing authority/reference metadata recorded")

        if score <= 0:
            continue

        expiry_warning: str | None = None
        if doc.expiry_date is None:
            expiry_warning = "Expiry/validity date unknown — human verification required."
        elif doc.expiry_date < today:
            expiry_warning = f"Document expired on {doc.expiry_date.isoformat()}."
        elif (
            tender.submission_deadline is not None
            and doc.expiry_date < tender.submission_deadline.date()
        ):
            expiry_warning = (
                f"Document expires ({doc.expiry_date.isoformat()}) before tender deadline."
            )

        candidates.append(
            CandidateEvidenceMatch(
                company_document_id=doc.id,
                filename=doc.filename,
                document_type=doc.document_type,
                status=doc.status,
                processing_status=doc.processing_status,
                relevance_score=min(100, score),
                matched_signals=signals,
                matched_pages=matched_pages,
                expiry_date=doc.expiry_date,
                expiry_date_source=doc.expiry_date_source,
                expiry_warning=expiry_warning,
                notice="Potentially relevant evidence — human review required.",
            )
        )

    candidates.sort(key=lambda c: c.relevance_score, reverse=True)
    return candidates

