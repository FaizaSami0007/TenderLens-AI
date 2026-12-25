# RAG Architecture (Phase 9)

## Pipeline Stages
1. Authenticate user and verify `(company_id, tender_id, user_id)` ownership.
2. `QueryNormalizer`: cleans question (max `1000` chars) and extracts lexical tokens.
3. `DocumentChunker`: indexes extracted `DocumentPage` rows (`extraction_status == "extracted"`, excluding `ocr_required`) into `document_chunks` (`max 1000` chars, `150` char overlap, preserving `page_no` and `section_ref`).
4. `RetrievalService`: executes PostgreSQL `plainto_tsquery` + `ts_rank_cd` over `document_chunks.search_vector` (GIN-indexed) with keyword fallback, plus matching `TenderRequirement` records.
5. `ContextBuilder`: assembles a bounded context (`MAX_CONTEXT_CHARS = 12000`) wrapping document text in `<untrusted_tender_source>`.
6. `AIAnswerProvider` (`UnconfiguredAIAnswerProvider` while `ADR-007` is Proposed).
7. `SourceCitationValidator`: verifies every citation's `source_document_id`, `page_no`, and excerpt grounding before persisting.
