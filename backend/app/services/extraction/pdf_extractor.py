"""Deterministic PyMuPDF page-by-page PDF text extractor."""

from dataclasses import dataclass

import fitz

_MIN_EXTRACTED_CHARS_FOR_TEXT_PAGE = 50


@dataclass(frozen=True)
class ExtractedPageResult:
    """Extraction outcome for a single 1-based PDF page."""

    page_no: int
    raw_text: str
    char_count: int
    ocr_used: bool
    # 'not_required' | 'ocr_required' | 'ocr_attempted' | 'ocr_completed' | 'ocr_failed'
    ocr_status: str
    extraction_status: str  # 'extracted' | 'ocr_required' | 'empty' | 'failed'
    error_message: str | None = None


@dataclass(frozen=True)
class PDFExtractionSummary:
    """Complete deterministic extraction result preserving original page numbers."""

    page_count: int
    extracted_page_count: int
    ocr_required_page_count: int
    processing_status: str  # 'completed' | 'completed_with_warnings' | 'failed'
    pages: list[ExtractedPageResult]
    error_code: str | None = None
    error_message: str | None = None


def extract_pdf_pages(content: bytes) -> PDFExtractionSummary:
    """Extract text page-by-page using PyMuPDF while preserving 1-based page numbers."""
    try:
        doc = fitz.open(stream=content, filetype="pdf")
    except Exception:
        return PDFExtractionSummary(
            page_count=0,
            extracted_page_count=0,
            ocr_required_page_count=0,
            processing_status="failed",
            pages=[],
            error_code="EXTRACTION_OPEN_FAILED",
            error_message="Unable to open PDF for text extraction.",
        )

    pages: list[ExtractedPageResult] = []
    extracted_count = 0
    ocr_required_count = 0
    has_warnings = False

    try:
        total_pages = doc.page_count
        for idx in range(total_pages):
            page_no = idx + 1  # Always preserve 1-based original page number
            try:
                page = doc.load_page(idx)
                raw_text = page.get_text("text") or ""
                stripped = raw_text.strip()
                char_count = len(stripped)

                if char_count >= _MIN_EXTRACTED_CHARS_FOR_TEXT_PAGE:
                    status_str = "extracted"
                    ocr_status_str = "not_required"
                    extracted_count += 1
                else:
                    has_visuals = bool(page.get_images(full=False) or page.get_drawings())
                    if has_visuals or char_count > 0:
                        status_str = "ocr_required"
                        ocr_status_str = "ocr_required"
                        ocr_required_count += 1
                        has_warnings = True
                    else:
                        status_str = "empty"
                        ocr_status_str = "not_required"
                        has_warnings = True

                pages.append(
                    ExtractedPageResult(
                        page_no=page_no,
                        raw_text=raw_text,
                        char_count=char_count,
                        ocr_used=False,  # OCR not executed in PyMuPDF-only pass
                        ocr_status=ocr_status_str,
                        extraction_status=status_str,
                    )
                )
            except Exception:
                has_warnings = True
                pages.append(
                    ExtractedPageResult(
                        page_no=page_no,
                        raw_text="",
                        char_count=0,
                        ocr_used=False,
                        ocr_status="not_required",
                        extraction_status="failed",
                        error_message=f"Failed to extract text from page {page_no}.",
                    )
                )
    finally:
        doc.close()

    if total_pages == 0:
        final_status = "failed"
    elif has_warnings:
        final_status = "completed_with_warnings"
    else:
        final_status = "completed"

    return PDFExtractionSummary(
        page_count=total_pages,
        extracted_page_count=extracted_count,
        ocr_required_page_count=ocr_required_count,
        processing_status=final_status,
        pages=pages,
    )
