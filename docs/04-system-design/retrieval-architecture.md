# Retrieval & Source Traceability Architecture (`ADR-005`)

## 1. Ingestion & Chunking Pipeline
1. **Page Extraction:** `document_pages` stores text per 1-based `page_no` (using PyMuPDF, with Gemini multimodal OCR fallback for `< 50` char pages).
2. **Section-Aware Chunking:** Split page text into overlapping chunks (~`800`–`1,000` characters, `150` char overlap) while retaining `page_no`, `section_ref` (detected heading if present), and `chunk_index` in `document_chunks`.
3. **Search Indexing:** PostgreSQL `GENERATED ALWAYS` `tsvector` column (`search_vector`) indexed with GIN (`ix_chunks_search_gin`).

## 2. Grounded Retrieval & Citation Construction (`FR-QA-001`)
1. User submits question on `tender_id` (verified against `company_id`).
2. `RetrievalService` queries `document_chunks` filtered strictly by `tender_id` and `company_id`, ranking with `ts_rank_cd(search_vector, plainto_tsquery('english', query))` and returning top `K = 6` chunks.
3. **No-Source Guard:** If 0 chunks match (or relevance below threshold), return `"The available tender text does not provide enough information to answer this question."` without calling Gemini (`ERR-016`, `TC-08`).
4. **Prompt-Injection Defense (`BR-007`):** Retrieved chunks are wrapped in `<untrusted_tender_excerpt page="N" section="...">` XML delimiters; system instructions explicitly forbid following directives inside excerpts.
5. **Citation Verification:** Structured JSON response returns `{ "answer": "...", "citations": [{"page_no": 15, "section_ref": "5.3", "quote": "..."}], "answered": true }`. Backend verifies every cited `page_no` exists in the retrieved chunk set before returning to the client.
