# ADR-005: Vector Retrieval — Defer `pgvector` Extension for MVP

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
Determine whether `pgvector` embeddings are required for MVP Tender Q&A (`FR-QA-001`) and Evidence Matching (`FR-MATCH-001`), or whether simpler PostgreSQL full-text + lexical/hybrid retrieval suffices.

## 2. Alternatives Considered
1. **PostgreSQL Full-Text Search (`tsvector` / `ts_rank`) + Page-Tagged Chunking:** Zero extra DB extension, works on every managed Postgres host (including free tiers), deterministic, fast for single-tender 20–150 page PDFs.
2. **`pgvector` Embeddings (`text-embedding-004` / Gemini embeddings):** Better semantic recall for paraphrased queries, but requires embedding API calls on every chunk, extra vector index management, and host `pgvector` support.

## 3. Recommendation & Consequences
**Defer `pgvector` for the initial MVP**; implement **page-aware chunking + PostgreSQL `tsvector` full-text search (with optional Gemini embedding upgrade behind the `RetrievalService` interface)**.
- **Rationale:** Single-tender Q&A searches within 1 document (typically 50–300 chunks). `tsvector` + top-K chunk ranking (or passing top-ranked page chunks directly to Gemini) avoids extra embedding latency/cost and guarantees zero `pgvector` hosting blockers, while keeping `RetrievalService` cleanly swappable.
- **Human Approval:** Required at Milestone Gate `G3`.
