# ADR-006: OCR Strategy — PyMuPDF Primary + Tesseract / Gemini Multimodal Fallback

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
Procurement PDFs in Pakistan often include scanned annexures, stamped pages, or complex tables where PyMuPDF native text extraction yields little or no text.

## 2. Alternatives Considered
1. **PyMuPDF (`fitz`) only:** Fast and accurate for digital PDFs, fails on scanned pages.
2. **PyMuPDF + Tesseract (`pytesseract`):** Open-source, offline, good English support, moderate table layout accuracy, requires `tesseract-ocr` binary in Docker/Render; weak Urdu support without extra traineddata.
3. **PyMuPDF + Gemini Native Multimodal PDF/Page Image Fallback:** Gemini natively processes PDF pages/images with strong layout, table, and multilingual (English + Urdu) understanding without OS-level Tesseract binaries, at small per-page API token cost.

## 3. Recommendation & Consequences
Use **PyMuPDF (`fitz`) as primary extractor**; when a page has `< 50` extractable characters (scanned/image page), route that page/document to **Gemini Multimodal OCR fallback** (with `Tesseract` as an optional local offline adapter behind `OCRExtractor` interface).
- **Consequences:** Eliminates brittle OS binary dependencies on Render, handles complex tables and English/Urdu mixed scans better, and flags all OCR-derived pages with `ocr_used = true` and uncertainty notices (`ERR-005`, `ERR-006`).
- **Human Approval:** Required at Milestone Gate `G3`.
