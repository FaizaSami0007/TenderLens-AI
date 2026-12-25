# PDF Extraction Implementation (`Phase 6`)

## 1. Deterministic PyMuPDF Extraction (`backend/app/services/extraction/pdf_extractor.py`)
- Uses **PyMuPDF (`fitz`)** synchronously in a bounded transaction (no Gemini or external OCR calls in Phase 6).
- Iterates pages `1..N` in original document order and persists `DocumentPage` rows with exact 1-based `page_no` (never renumbering pages if an earlier or middle page fails).

## 2. Scanned & OCR-Required Detection Heuristic
- Each page is evaluated via `page.get_text("text")`:
  - `len(stripped_text) >= 50`: `extraction_status = 'extracted'`, `ocr_used = false`.
  - `len(stripped_text) < 50` and (`page.get_images()` or `page.get_drawings()` or `len > 0`): `extraction_status = 'ocr_required'`, `ocr_used = true`.
  - `0` chars and no images/drawings: `extraction_status = 'empty'`.
  - Page-level exception: `extraction_status = 'failed'` with safe `error_message`.
- Original PDFs are preserved in private storage for future OCR processing (`ADR-006`).
- Reprocessing (`/reprocess`) deletes prior `DocumentPage` rows in a transaction and re-extracts from the preserved PDF idempotently.
