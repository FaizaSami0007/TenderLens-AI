# Decision Log

| ID | Date | Decision | Rationale | Status |
|---|---|---|---|---|
| D-001 | 2026-12-25 | Initial scope focuses on IT/software tenders | Keep the first release achievable and coherent | Proposed |
| D-002 | 2026-12-25 | Use modular monolith architecture | Lower operational complexity for a student MVP | Proposed |
| D-003 | 2026-12-25 | Matching states are Matched / Gap Identified / Needs Verification | Avoid overstating AI conclusions | Proposed |
| D-004 | 2026-12-25 | Record procurement authority/jurisdiction per tender | Avoid conflating different procurement regimes | Proposed |
| D-005 | 2026-12-25 | Use Navy/Teal/Neutral visual theme | Professional, calm and readable interface | Proposed |
| D-006 | 2026-12-25 | Frontend baseline: React, TypeScript, Vite, Tailwind CSS, shadcn/ui, Lucide icons | Standardized modern UI stack with accessible components | Proposed |
| D-007 | 2026-12-25 | Backend baseline: Python 3.12, FastAPI, SQLAlchemy, Alembic, PostgreSQL | Typed API, ORM, and schema migrations with relational integrity | Proposed |
| D-008 | 2026-12-25 | Server-side Gemini API with structured JSON output & Pydantic validation | Keeps API keys off client and enforces schema reliability | Proposed |
| D-009 | 2026-12-25 | PDF extraction via PyMuPDF; OCR fallback deferred to evaluation | Fast native text extraction first; OCR selected after corpus testing | Proposed |
| D-010 | 2026-12-25 | Use pgvector only if justified by retrieval architecture | Avoid unnecessary DB extension complexity if simpler retrieval suffices | Proposed |
| D-011 | 2026-12-25 | Hosting baseline: Vercel (FE), Render or equivalent (BE), managed PostgreSQL, private object storage | Low-ops managed deployment matching modular monolith | Proposed |
| D-012 | 2026-12-25 | Standardize API base path to `/api/v1` across `.env.example` and `api-specification.md` | Resolves Phase 0 `/api` vs `/api/v1` inconsistency | Accepted |
| D-013 | 2026-12-25 | Add `--color-info` (`#2563EB`) and `--color-teal-700` (`#11706A`) to Navy/Teal palette | Distinguish AI-candidate tags from `Matched` state and provide accessible hover/button contrast | Proposed |
| D-014 | 2026-12-25 | Keep optional Tender Comparison (`SCR-OPT-01`) as secondary action in Tender Library, not in primary sidebar | Prevents sidebar overcrowding and protects MVP focus | Proposed |
| D-015 | 2026-12-25 | Phase 3 ADRs (`ADR-001`–`ADR-010`): Modular monolith, JWT+HttpOnly refresh, PG-backed `analysis_jobs`, PG `tsvector` (defer `pgvector`), PyMuPDF+Gemini OCR fallback, `gemini-2.5-flash` (`google-genai` configurable), `StorageAdapter` (Local/S3-R2), `/api/v1` REST, Alembic | Complete implementation-ready technical baseline grounded in official docs | Proposed |
| D-016 | 2026-12-25 | Phase 4 minimum ADR-002 auth implementation: JWT Bearer (`60m`) + `HttpOnly` refresh cookie + `users.token_version` logout revocation | Enables secure Phase 4 backend auth & tenant isolation without locking ADR-002 permanently | Proposed |
| D-017 | 2026-12-25 | Implement frontend in existing `frontend/` directory rather than `apps/web/` | Preserves starter repository layout without duplicating directories | Accepted |
| D-018 | 2026-12-25 | Store JWT access token strictly in memory in frontend; redirect to `/login` on expiry/reload until `/auth/refresh` is added | Avoids insecure `localStorage` token storage and avoids inventing an unimplemented refresh endpoint | Accepted |
| D-019 | 2026-12-25 | Extend `document_pages` with nullable `company_document_id` + XOR check constraint and synchronous PyMuPDF extraction (`< 50` chars + visual = `ocr_required`) | Reuses existing schema without duplicate page tables and avoids unapproved background queue/OCR providers | Accepted |
| D-020 | 2026-12-25 | Add truthful `ocr_status` enum (`not_required`..`ocr_failed`) keeping `ocr_used=false`, and pause live Gemini execution under `UnconfiguredAIProvider` (`503`) until `ADR-007` is approved | Prevents false OCR claims and respects Proposed `ADR-007` governance gate | Accepted |

## Decisions Requiring Human Confirmation (Before Phase 4 Implementation)
1. **Approve Phase 3 ADRs (`ADR-001`–`ADR-010`)** at Milestone Gate `G3`.
2. **Confirm `GEMINI_MODEL` default (`gemini-2.5-flash`)** and verify `GEMINI_API_KEY` quota/billing before Phase 7.
3. **Confirm production private storage provider** (Cloudflare R2 vs AWS S3) before Phase 12.
4. **Confirm `[Proposed]` quantitative NFR targets** in `non-functional-requirements.md`.

Update status to Accepted/Rejected only after review.

## Phase 8 Decisions
- **DEC-P8-01 (Deterministic Candidate Matching):** Because `ADR-007` (Gemini model) remains `Proposed`, Phase 8 implements deterministic keyword/type-affinity candidate matching (`candidate_matcher.py`) with explicit `"Potentially relevant evidence — human review required."` notices rather than faking semantic AI matching.
- **DEC-P8-02 (Dedicated `compliance_audit_history`):** Created an append-only `compliance_audit_history` table (migration `0005_phase8_compliance_audit`) instead of overloading `ai_analysis_history`, preserving clean separation between AI execution logs and human compliance review decisions.

## Phase 9 Decisions
- **DEC-P9-01 (PostgreSQL Lexical Retrieval & `ADR-007` Gate):** Implemented `DocumentChunker` and `RetrievalService` using PostgreSQL `tsvector` + GIN (`document_chunks`), while keeping `UnconfiguredAIAnswerProvider` (`provider_unavailable` with retrieved source passages) active until `ADR-007` is approved.
- **DEC-P9-02 (User-Private Tender Conversations):** Enforced `(company_id, tender_id, user_id)` ownership on `tender_conversations` and `tender_messages` so users cannot read another user's private Q&A history.

## Phase 10 Decisions
- **DEC-P10-01 (Extend `proposal_drafts` + Granular Sections & Matrix):** Reused `proposal_drafts` for immutable version snapshots (`v1..vN`) and added `proposal_sections` (with `edit_version` optimistic locking) and `proposal_compliance_responses` so ordinary saves never overwrite version history or mutate Phase 8 `compliance_results`.
- **DEC-P10-02 (Dependency-Free OOXML `.docx` Streaming Export):** Implemented private in-memory `.docx` generation via Python `zipfile` + `xml.sax.saxutils.escape` rather than adding unapproved external packages or storing public static files.

## Phase 12C Owner Approvals (2026-12-26)
- **D-007 (Accepted — Deterministic-Only Initial Launch):** Approved deterministic-only initial launch (`ADR-007`). Gemini is not activated and no `GEMINI_API_KEY` is required; `UnconfiguredAIProvider` / `UnconfiguredAIAnswerProvider` remain active with explicit UI/API unavailability notices.
- **D-008 (Accepted — Single-Instance Persistent Private Disk):** Approved single-instance backend deployment with durable persistent private disk (`ADR-008`). Multi-instance scaling and distributed object storage are out of scope for the initial release; backup coverage must include uploaded documents.
- **D-009 (Target Architecture Approved; Provisioning Not Authorized):** Originally approved Vercel (frontend), Render single instance with persistent disk (backend), Managed PostgreSQL 17 (2026-12-26). *Superseded by Phase 12E revision below.*
- **D-009 (Revised 2026-12-26 — Owner-Approved Target Architecture; Technical Feasibility & Deployment Readiness Pending Verification):**
  - **Frontend:** Vercel (`React + TypeScript + Vite`).
  - **Backend:** Owner-managed FastAPI server (single instance initially, reachable via secure HTTPS API endpoint if remote access is required).
  - **Database:** Owner-managed PostgreSQL 17 (never exposed directly to the public internet).
  - **Document Storage:** Private persistent local/server disk (`UPLOAD_DIR`) attached to the backend host (never Vercel's ephemeral filesystem).
  - *Authorization Boundary:* Architecture approval only; does NOT authorize deploying, opening firewall ports, or exposing the owner's local machine to the internet.
- **D-010 (Backup Policy Targets Approved; Implementation/Verification Pending):** Approved targets: `RPO = 24h`, `RTO = 2h`, `Retention = 30 days` covering both PostgreSQL and persistent uploaded-document storage. Compliance is not claimed until implemented and tested end-to-end.
