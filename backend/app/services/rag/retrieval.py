"""Tenant-isolated PostgreSQL lexical retrieval over tender chunks and requirements."""

import re
import uuid
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.tender_document import TenderDocument
from app.models.tender_requirement import TenderRequirement
from app.services.rag.chunker import DocumentChunker

_STOPWORDS = {
    "what",
    "when",
    "where",
    "which",
    "who",
    "whom",
    "whose",
    "how",
    "does",
    "this",
    "that",
    "the",
    "and",
    "for",
    "are",
    "with",
    "from",
    "about",
    "tender",
    "document",
    "please",
    "tell",
    "give",
    "must",
    "shall",
}


@dataclass(frozen=True)
class RetrievedPassage:
    """Single lexical search hit with strict document/page provenance."""

    chunk_id: uuid.UUID
    tender_document_id: uuid.UUID
    filename: str
    page_no: int
    section_ref: str | None
    content: str
    lexical_rank: float


@dataclass(frozen=True)
class RetrievedRequirement:
    """Matching extracted requirement scoped to the same tender."""

    requirement_id: uuid.UUID
    category: str
    requirement_text: str
    page_no: int | None
    source_document_id: uuid.UUID | None
    source_quote: str | None
    review_status: str


@dataclass(frozen=True)
class RetrievalResult:
    """Bounded lexical retrieval bundle + honest extraction coverage metadata."""

    normalized_query: str
    keywords: list[str]
    passages: list[RetrievedPassage]
    requirements: list[RetrievedRequirement]
    extracted_page_count: int
    ocr_required_page_count: int


class QueryNormalizer:
    """Normalizes user questions and extracts lexical search tokens."""

    @staticmethod
    def normalize(question: str) -> tuple[str, list[str]]:
        cleaned = re.sub(r"\s+", " ", question).strip()[:1000]
        tokens = re.findall(r"[a-z0-9]{2,}", cleaned.lower())
        keywords: list[str] = []
        seen: set[str] = set()
        for tok in tokens:
            if tok not in _STOPWORDS and tok not in seen:
                seen.add(tok)
                keywords.append(tok)
        return cleaned, keywords[:15]


class RetrievalService:
    """PostgreSQL tsvector + keyword fallback retrieval scoped to (company_id, tender_id)."""

    @staticmethod
    def ensure_tender_indexed(
        db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
    ) -> tuple[list[TenderDocument], int, int]:
        docs = list(
            db.scalars(
                select(TenderDocument).where(
                    TenderDocument.tender_id == tender_id,
                    TenderDocument.company_id == company_id,
                    TenderDocument.processing_status != "deleted",
                )
            )
        )
        extracted_pages = 0
        ocr_pages = 0
        indexed_any = False

        for doc in docs:
            extracted_pages += doc.extracted_page_count
            ocr_pages += doc.ocr_required_page_count
            if doc.extracted_page_count > 0:
                has_chunk = db.scalar(
                    select(DocumentChunk.id)
                    .where(
                        DocumentChunk.tender_document_id == doc.id,
                        DocumentChunk.company_id == company_id,
                    )
                    .limit(1)
                )
                if has_chunk is None:
                    DocumentChunker.index_tender_document(
                        db,
                        company_id=company_id,
                        tender_id=tender_id,
                        tender_document_id=doc.id,
                    )
                    indexed_any = True

        if indexed_any:
            db.commit()

        return docs, extracted_pages, ocr_pages

    @staticmethod
    def retrieve(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        question: str,
        limit: int = 8,
    ) -> RetrievalResult:
        normalized_q, keywords = QueryNormalizer.normalize(question)
        docs, extracted_pages, ocr_pages = RetrievalService.ensure_tender_indexed(
            db, company_id=company_id, tender_id=tender_id
        )
        doc_name_by_id = {d.id: d.filename for d in docs}
        active_doc_ids = list(doc_name_by_id.keys())

        passages: list[RetrievedPassage] = []
        if active_doc_ids and normalized_q:
            ts_query = func.plainto_tsquery("english", normalized_q)
            rank_expr = func.ts_rank_cd(DocumentChunk.search_vector, ts_query)
            rows = db.execute(
                select(DocumentChunk, rank_expr.label("rank"))
                .where(
                    DocumentChunk.company_id == company_id,
                    DocumentChunk.tender_id == tender_id,
                    DocumentChunk.tender_document_id.in_(active_doc_ids),
                    DocumentChunk.search_vector.op("@@")(ts_query),
                )
                .order_by(rank_expr.desc(), DocumentChunk.page_no.asc())
                .limit(limit)
            ).all()

            for chunk, rank in rows:
                passages.append(
                    RetrievedPassage(
                        chunk_id=chunk.id,
                        tender_document_id=chunk.tender_document_id,
                        filename=doc_name_by_id.get(chunk.tender_document_id, "Tender Document"),
                        page_no=chunk.page_no,
                        section_ref=chunk.section_ref,
                        content=chunk.content,
                        lexical_rank=float(rank or 0.0),
                    )
                )

            # Fallback: exact keyword/token scan when plainto_tsquery returns 0 hits
            if not passages and keywords:
                candidates = list(
                    db.scalars(
                        select(DocumentChunk)
                        .where(
                            DocumentChunk.company_id == company_id,
                            DocumentChunk.tender_id == tender_id,
                            DocumentChunk.tender_document_id.in_(active_doc_ids),
                        )
                        .order_by(DocumentChunk.page_no.asc(), DocumentChunk.chunk_index.asc())
                        .limit(200)
                    )
                )
                scored: list[tuple[int, DocumentChunk]] = []
                for chunk in candidates:
                    low = chunk.content.lower()
                    hits = sum(1 for kw in keywords if kw in low)
                    if hits > 0:
                        scored.append((hits, chunk))
                scored.sort(key=lambda item: (-item[0], item[1].page_no))
                for hits, chunk in scored[:limit]:
                    passages.append(
                        RetrievedPassage(
                            chunk_id=chunk.id,
                            tender_document_id=chunk.tender_document_id,
                            filename=doc_name_by_id.get(
                                chunk.tender_document_id, "Tender Document"
                            ),
                            page_no=chunk.page_no,
                            section_ref=chunk.section_ref,
                            content=chunk.content,
                            lexical_rank=float(hits),
                        )
                    )

        # Retrieve relevant extracted requirements for the same tender
        reqs = list(
            db.scalars(
                select(TenderRequirement)
                .where(
                    TenderRequirement.company_id == company_id,
                    TenderRequirement.tender_id == tender_id,
                    TenderRequirement.review_status != "Rejected",
                )
                .order_by(TenderRequirement.page_no.asc().nulls_last())
                .limit(100)
            )
        )
        matched_reqs: list[tuple[int, TenderRequirement]] = []
        for req in reqs:
            hay = f"{req.category} {req.requirement_text} {req.source_quote or ''}".lower()
            hits = sum(1 for kw in keywords if kw in hay) if keywords else 0
            if hits > 0:
                matched_reqs.append((hits, req))
        matched_reqs.sort(key=lambda item: (-item[0], item[1].page_no or 9999))

        req_results = [
            RetrievedRequirement(
                requirement_id=r.id,
                category=r.category,
                requirement_text=r.requirement_text,
                page_no=r.page_no,
                source_document_id=r.source_document_id,
                source_quote=r.source_quote,
                review_status=r.review_status,
            )
            for _, r in matched_reqs[:5]
        ]

        return RetrievalResult(
            normalized_query=normalized_q,
            keywords=keywords,
            passages=passages,
            requirements=req_results,
            extracted_page_count=extracted_pages,
            ocr_required_page_count=ocr_pages,
        )
