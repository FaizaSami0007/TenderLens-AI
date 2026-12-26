# Phase 14A — Serverless Runtime Compatibility Matrix

**Date:** 2026-12-26  
**Vercel Limits (Verified):** **4.5 MB** request/response payload cap; **300s** default Fluid Compute timeout (up to 800s Pro); **500 MB** uncompressed Python bundle limit.

| Feature | Vercel Compatibility | Required Change | Risk |
|---|---|---|---|
| **Authentication** | **Compatible** | None (JWT + `HttpOnly` cookie; same-origin `/api/v1` improves cookie reliability) | Low (`F-13D-03` no `/refresh` remains) |
| **PostgreSQL access** | **Compatible with change** | Switch `session.py` to `NullPool` + pooled runtime URL + direct Alembic URL | Medium (connection exhaustion if unchanged) |
| **PDF upload (`<= 20 MB`)** | **Incompatible > 4.5 MB** | Use presigned PUT/client upload token for > 4.5 MB (or cap at 4 MB) | **High** (`413 Payload Too Large` > 4.5 MB) |
| **PDF extraction (`PyMuPDF`)** | **Compatible** | Fetch PDF bytes from cloud storage into `/tmp` or memory; under 500 MB bundle & 300s limit | Medium (large scanned PDFs) |
| **OCR** | **Compatible (No binary)** | None (`pytesseract` not installed; deterministic text/low-text warning only) | Low |
| **Compliance matching** | **Compatible** | None (request-scoped SQLAlchemy) | Low |
| **Tender assistant retrieval** | **Compatible** | None (PostgreSQL `tsvector`/GIN) | Low |
| **Proposal generation** | **Compatible** | None (deterministic DB assembly) | Low |
| **DOCX download** | **Compatible (`<= 4.5 MB`)** | None (in-memory OOXML `zipfile`, typically < 500 KB) | Low |
| **Background processing** | **Compatible** | None (all jobs currently execute synchronously within request) | Low |
| **Private storage** | **Incompatible as local disk** | Replace `LocalStorageAdapter` in production with R2 / Vercel Blob / S3 adapter | **High** (ephemeral `/var/task` filesystem) |
