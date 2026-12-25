"""Strict Pydantic and source-citation validation for AI extraction outputs."""

import re
import uuid
from dataclasses import dataclass

from pydantic import ValidationError

from app.schemas.analysis import AIExtractionOutput, ExtractedRequirementCandidate
from app.services.ai.provider import AIProviderError


@dataclass(frozen=True)
class ValidatedRequirementItem:
    """Validated, deduplicated requirement ready for PostgreSQL persistence."""

    candidate: ExtractedRequirementCandidate
    validation_status: str  # 'validated' | 'needs_review'
    source_pages: list[int]


@dataclass(frozen=True)
class ValidatedExtractionResult:
    """Complete validated extraction output with audit warnings."""

    items: list[ValidatedRequirementItem]
    warnings: list[str]


def _normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _quote_grounded_on_page(quote: str, page_text: str) -> bool:
    """Verify at least meaningful token overlap or substring presence on the cited page."""
    norm_quote = _normalize_text(quote)
    norm_page = _normalize_text(page_text)
    if not norm_quote or not norm_page:
        return False
    if norm_quote in norm_page:
        return True
    # Check meaningful words (>= 4 chars) overlap >= 60%
    words = [w for w in re.findall(r"[a-z0-9]{4,}", norm_quote)]
    if not words:
        return norm_quote[:12] in norm_page
    matched = sum(1 for w in words if w in norm_page)
    return (matched / len(words)) >= 0.6


def validate_extraction_output(
    *,
    raw_payload: dict,
    valid_pages_by_doc: dict[uuid.UUID, dict[int, tuple[str, str]]],
) -> ValidatedExtractionResult:
    """Validate raw AI JSON against strict schema, page existence, and source quotes.

    valid_pages_by_doc maps document_id -> {page_no: (raw_text, extraction_status)}.
    """
    try:
        parsed = AIExtractionOutput.model_validate(raw_payload)
    except ValidationError as exc:
        raise AIProviderError(
            code="MALFORMED_AI_OUTPUT",
            message="AI response failed structured schema validation.",
        ) from exc

    warnings = list(parsed.warnings)
    seen_keys: set[tuple[str, str, int]] = set()
    validated_items: list[ValidatedRequirementItem] = []

    for cand in parsed.requirements:
        doc_pages = valid_pages_by_doc.get(cand.source_document_id)
        if doc_pages is None:
            raise AIProviderError(
                code="INVALID_SOURCE_DOCUMENT",
                message="AI output referenced an invalid or unauthorized source_document_id.",
            )

        if cand.page_no not in doc_pages:
            raise AIProviderError(
                code="INVALID_SOURCE_PAGE",
                message=f"AI output cited non-existent page {cand.page_no}.",
            )

        all_pages = sorted({cand.page_no, *(p for p in cand.source_pages if p >= 1)})
        for p_no in all_pages:
            if p_no not in doc_pages:
                raise AIProviderError(
                    code="INVALID_SOURCE_PAGE",
                    message=f"AI output cited non-existent page {p_no} in source_pages.",
                )

        dedup_key = (cand.category, _normalize_text(cand.requirement_text), cand.page_no)
        if dedup_key in seen_keys:
            warnings.append(
                f"Duplicate requirement skipped on page {cand.page_no} ({cand.category})."
            )
            continue
        seen_keys.add(dedup_key)

        page_text, page_ext_status = doc_pages[cand.page_no]
        if page_ext_status != "extracted" or not _quote_grounded_on_page(
            cand.source_quote, page_text
        ):
            raise AIProviderError(
                code="UNGROUNDED_CITATION",
                message=(
                    f"AI supporting quote could not be verified on cited page {cand.page_no}."
                ),
            )

        val_status = "needs_review" if cand.extraction_status == "uncertain" else "validated"
        validated_items.append(
            ValidatedRequirementItem(
                candidate=cand,
                validation_status=val_status,
                source_pages=all_pages,
            )
        )

    return ValidatedExtractionResult(items=validated_items, warnings=warnings)
