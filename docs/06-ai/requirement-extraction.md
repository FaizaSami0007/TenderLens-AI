# Structured Requirement Extraction (`Phase 7`)

- **Schema (`backend/app/schemas/analysis.py`):** `AIExtractionOutput` containing `ExtractedRequirementCandidate` items across 15 procurement categories (`eligibility`, `registration_legal`, `financial`, `technical`, `experience`, `staffing`, `submission`, `mandatory_forms`, `deadline`, `bid_security`, `evaluation`, `contract`, `document`, `scope`, `other`).
- **Source Grounding (`validator.py`):**
  - Verifies `source_document_id` belongs to the tender.
  - Verifies `page_no` and all `source_pages` exist in `document_pages`.
  - Verifies `source_quote` against the cited page's extracted text; ungrounded quotes raise `UNGROUNDED_CITATION`.
  - Deduplicates identical `(category, normalized_text, page_no)` entries with a warning.
  - Confidence is model-estimated extraction confidence (`0.0`–`1.0`), never legal eligibility probability.
