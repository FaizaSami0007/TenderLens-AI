"""Page-preserving document chunker for PostgreSQL tsvector indexing."""

import re
import uuid

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.document_page import DocumentPage

CHUNK_MAX_CHARS = 1000
CHUNK_OVERLAP_CHARS = 150

_HEADING_RE = re.compile(
    r"^(?:section|clause|article|part|chapter)\s+[a-z0-9.\-]+(?:\s*[:\-–]\s*.+)?$",
    re.IGNORECASE,
)


def _detect_section_heading(text: str) -> str | None:
    """Return an explicit section/clause heading if present on a leading line, else None."""
    for line in text.splitlines()[:5]:
        cleaned = line.strip()
        if 4 <= len(cleaned) <= 120 and _HEADING_RE.match(cleaned):
            return cleaned[:150]
    return None


def split_page_text(
    text: str, *, max_chars: int = CHUNK_MAX_CHARS, overlap: int = CHUNK_OVERLAP_CHARS
) -> list[str]:
    """Split a single page's extracted text into bounded chunks with limited overlap."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    n = len(cleaned)
    while start < n:
        end = min(start + max_chars, n)
        if end < n:
            split_at = cleaned.rfind(" ", start + max_chars // 2, end)
            if split_at > start:
                end = split_at
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - overlap, start + 1)
    return chunks


class DocumentChunker:
    """Indexes extracted tender document pages into `document_chunks` preserving page_no."""

    @staticmethod
    def index_tender_document(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        tender_document_id: uuid.UUID,
    ) -> int:
        """Rebuild `DocumentChunk` rows strictly from extracted pages (excluding OCR-required)."""
        db.execute(
            delete(DocumentChunk).where(
                DocumentChunk.tender_document_id == tender_document_id,
                DocumentChunk.company_id == company_id,
            )
        )

        pages = list(
            db.scalars(
                select(DocumentPage)
                .where(
                    DocumentPage.tender_document_id == tender_document_id,
                    DocumentPage.extraction_status == "extracted",
                )
                .order_by(DocumentPage.page_no.asc())
            )
        )

        chunk_idx = 0
        for page in pages:
            section_ref = _detect_section_heading(page.raw_text)
            for piece in split_page_text(page.raw_text):
                db.add(
                    DocumentChunk(
                        tender_document_id=tender_document_id,
                        tender_id=tender_id,
                        company_id=company_id,
                        chunk_index=chunk_idx,
                        page_no=page.page_no,
                        section_ref=section_ref,
                        content=piece,
                    )
                )
                chunk_idx += 1

        db.flush()
        return chunk_idx
