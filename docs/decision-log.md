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

## Decisions Requiring Human Confirmation (Deferred to Phase 3 Architecture / Design)
1. **Gemini Model ID:** Select and verify target `GEMINI_MODEL` before AI integration.
2. **OCR Fallback Engine:** Select OCR tool (e.g., Tesseract, PaddleOCR, or Gemini multimodal) after testing `sample-data/scanned-tender/`.
3. **Retrieval Architecture:** Confirm whether `pgvector` is required for Tender Q&A (`FR-QA-001`).
4. **Auth & Session Strategy:** Confirm JWT vs HTTP-only cookies and single-user vs multi-user MVP scope.
5. **Background Job Runner:** Confirm async job execution mechanism for `Queued` tender analysis (`BackgroundTasks` vs worker queue).
6. **Production Private Object Storage:** Select S3-compatible / R2 / managed storage provider for Render deployment.
7. **Quantitative NFR Targets:** Confirm `[Proposed]` targets in `non-functional-requirements.md` (API latency, max 150 pages / 20 MB, >= 8 char password).

Update status to Accepted/Rejected only after review.
