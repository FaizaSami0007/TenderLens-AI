# Retrieval Strategy (Phase 9)

## Implemented Lexical Retrieval
Uses existing PostgreSQL 17 `tsvector` (`Computed("to_tsvector('english', content)", persisted=True)`) and `ix_chunks_search_gin` GIN index on `document_chunks`, strictly filtered by `company_id` and `tender_id`.

## Limitations & Future Semantic Retrieval
- Lexical retrieval does not perform semantic synonym matching or vector similarity.
- `ocr_required` pages are explicitly excluded from `document_chunks` and reported in `ocr_required_page_count` and `limitations_json`.
- `pgvector` and embedding APIs remain deferred (`ADR-005`).
