# ADR-009: Frontend/Backend Communication — REST JSON under `/api/v1`

- **Status:** Accepted
- **Date:** 2026-12-25

## 1. Problem
Standardize API versioning, request/response envelopes, pagination, and error handling between React/TypeScript and FastAPI.

## 2. Decision
- **Base Path:** `/api/v1` (aligned across `.env.example` and `api-specification.md`, per `D-012`).
- **Payloads:** JSON for standard requests/responses; `multipart/form-data` for file uploads; `StreamingResponse` / file download for private document retrieval and report export.
- **Standard Error Envelope:** `{ "error": { "code": "...", "message": "...", "request_id": "...", "details": [...] } }`. Never expose stack traces or provider secrets.
- **Pagination:** `?page=1&page_size=20` returning `{ "items": [...], "total": N, "page": 1, "page_size": 20 }`.
