# Deployment Architecture & Technical Roadmap

## 1. Deployment Topology
- **Frontend (`Vercel`):** React + TypeScript + Vite static build; `VITE_API_BASE_URL=https://<backend-domain>/api/v1`.
- **Backend (`Render`):** Python 3.12 + FastAPI + Uvicorn; `APP_ENV=production`, strict `CORS_ORIGINS` (Vercel origin only), HTTPS enforced.
- **Database (`Managed PostgreSQL`):** Automated daily backups, TLS connection (`sslmode=require`), Alembic migrations run during release step (`alembic upgrade head`).
- **Private Storage (`Cloudflare R2 / AWS S3`):** Private bucket with public access blocked (`ADR-008`).
- **Health & Monitoring:** `GET /api/v1/health` checks app + DB connectivity; structured logs with `request_id` (no sensitive payloads).
- **Rollback Strategy:** Render instant rollback to previous image; Alembic forward-fix migrations for schema changes (never drop user tables on rollback).

## 2. Technical Implementation Roadmap (Phases 4–12)
| Phase | Scope | Key Deliverables | Primary Dependencies |
|---|---|---|---|
| **Phase 4** | Backend Foundation | FastAPI app, SQLAlchemy models, Alembic migrations, Auth/RBAC, `company_id` isolation, health check | Git installed locally, PostgreSQL 17 |
| **Phase 5** | Frontend Foundation | Vite + React + TS + Tailwind + shadcn/ui, Design System tokens, App Shell, Auth screens (`SCR-01`–`SCR-05`) | Phase 4 Auth API |
| **Phase 6** | Document Management | `StorageAdapter`, Company Profile/Docs (`SCR-12`, `SCR-13`), Tender Upload (`SCR-07`) & PyMuPDF/OCR extraction | Phase 4 & 5 |
| **Phase 7** | AI Intelligence | `google-genai` adapter, versioned `prompts/*.md`, `analysis_jobs` (`SCR-08`), Requirements Explorer/Detail (`SCR-10`, `SCR-11`) | Phase 6, `GEMINI_API_KEY` |
| **Phase 8** | Evidence Matching | Matching service, `SCR-14`, Compliance Center (`SCR-15`), `BR-004`/`BR-005` enforcement | Phase 6 & 7 |
| **Phase 9** | RAG Assistant | `document_chunks` + `tsvector` retrieval, `SCR-16` Tender AI Assistant with citations | Phase 6 & 7 |
| **Phase 10** | Bid Prep & Reports | `SCR-17` Bid Workspace (`[MISSING: ...]`), `SCR-18` Reports & Export, `SCR-19` Deadlines | Phase 7 & 8 |
| **Phase 11** | QA & Evaluation | Automated `TC-01`–`TC-35`, AI accuracy eval on `sample-data/`, Usability testing (`UT-01`–`UT-09`) | Phase 4–10 |
| **Phase 12** | Deployment & Handover | Vercel + Render + Managed PG + R2 production deploy, smoke tests, User Guide & Academic Report | Phase 11 |
