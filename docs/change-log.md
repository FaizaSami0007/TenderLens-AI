# Change Log

| Version | Date | Change | Author |
|---|---|---|---|
| 0.1.0 | 2026-12-25 | Initial planning and project scaffold | Project owner |
| 0.1.1 | 2026-12-25 | Phase 0 repository audit, security baseline, tech stack & governance updates | Phase 0 Audit |
| 0.2.0 | 2026-12-25 | Phase 1 SRS finalization: FRs, NFRs, UCs, BRs, personas, stakeholders, RTM, error handling, MVP scope, data dictionary & API alignment | Phase 1 Requirements |
| 0.3.0 | 2026-12-25 | Phase 2 HCI, UX, Design System, 20 screen specs, 12 wireframes, responsive/accessibility specs & usability test plan | Phase 2 Design |
| 0.4.0 | 2026-12-25 | Phase 3 System Architecture, 10 ADRs, 16-table PostgreSQL schema, ERD, indexing, API contracts, security, threat model & deployment roadmap | Phase 3 Architecture |
| 0.5.0 | 2026-12-25 | Phase 4 Backend Foundation: FastAPI app, Pydantic Settings, 16 SQLAlchemy models, Alembic 0001 migration, Argon2id/JWT auth, tenant isolation, tests & docs | Phase 4 Backend |
| 0.5.1 | 2026-12-25 | Phase 4A Closure: PostgreSQL 17 recovery, live Alembic verification on tenderlens/tenderlens_test, 16/16 pytest passing | Phase 4A Closure |
| 0.6.0 | 2026-12-25 | Phase 5 Frontend Foundation: Vite/React/TS/Tailwind, Navy/Teal design system, AppShell, Auth UI, Dashboard, Company Profile & 14 Vitest tests | Phase 5 Frontend |
| 0.7.0 | 2026-12-25 | Phase 6 Document Management & PDF Extraction: Alembic 0002, StorageAdapter, PDF validator, PyMuPDF extractor, company/tender doc APIs, Company Documents UI & tests | Phase 6 Documents |
| 0.8.0 | 2026-12-25 | Phase 7 Tender Workspace CRUD & AI Intelligence: Alembic 0003, OCR semantics fix, Tender CRUD, AIProviderAdapter, strict source-grounding validator, Tender Library/Detail UI & tests | Phase 7 Tenders & AI |
| 0.9.0 | 2026-12-25 | Phase 8 Evidence Matching & Compliance Center: Alembic 0005, deterministic candidate matcher, BR-004/BR-005 compliance service, append-only `compliance_audit_history`, Compliance Center UI & tests | Phase 8 Compliance |
| 0.10.0 | 2026-12-25 | Phase 9 Source-Grounded Tender Assistant & Retrieval-Augmented Q&A: Alembic 0006, `DocumentChunker`, PostgreSQL `tsvector` retrieval, `SourceCitationValidator`, `tender_qa_v1` prompt, Tender Assistant UI & tests | Phase 9 Assistant & RAG |
| 0.11.0 | 2026-12-25 | Phase 10 Bid Preparation & Proposal Drafting: Alembic 0007, 13-section deterministic drafting, Compliance Response Matrix, immutable versioning/restore, OOXML `.docx` export, Proposal Workspace UI & tests | Phase 10 Proposals |
| 0.11.1 | 2026-12-26 | Phase 11 System-Wide QA & Release Readiness: E2E/IDOR/DOCX/latency verification (`test_phase11_qa.py`), Vitest timeout stabilization (`DEF-P11-01`/`02`), 33/33 pytest, 24/24 Vitest & QA reports | Phase 11 QA |
| 0.12.0 | 2026-12-26 | Phase 12 Deployment Preparation & Handover: `backend/Dockerfile`, `.dockerignore`, `.env.production.example`, `frontend/vercel.json`, `.github/workflows/ci.yml`, `scripts/smoke_test.py` & `docs/08-deployment/` runbooks | Phase 12 Deployment |
| 0.12.1 | 2026-12-26 | Phase 12A Blocker Resolution & Staging Readiness: `react-router-dom@^7.18.8` (`0` prod vulnerabilities), isolated `pg_dump`/`pg_restore` test (`22` tables), blocker register & verification docs | Phase 12A Readiness |
| 0.12.2 | 2026-12-26 | Phase 12B Owner Decision Gate & Controlled Release Planning: full dev-only `npm audit` analysis, `D-007`–`D-010` Owner Decision Register, 18-item Release-Readiness Matrix & final assessment | Phase 12B Gate |
| 0.12.3 | 2026-12-26 | Phase 12C Approved Architecture Finalization: formalized `ADR-007`/`ADR-008`/`D-009`/`D-010`, upgraded `vitest@5` + `jsdom@29` (`0` total `npm audit` vulnerabilities), verified Render/Vercel compatibility & preflight | Phase 12C Final |
| 0.12.4 | 2026-12-26 | Phase 12D Container Verification & Staging Authorization Package: CI `docker-verify` job, `scripts/check_storage_integrity.py`, backup automation design & execution-ready staging runbook | Phase 12D Staging Pkg |
| 0.12.5 | 2026-12-26 | Phase 12E Owner-Managed Backend Architecture & Vercel Adaptation: revised `D-009`, network/tunnel feasibility, Windows vs Linux server assessment, PG17/storage/backup adaptation & `frontend/.env.production.example` | Phase 12E Adaptation |
| 0.12.6 | 2026-12-26 | Phase 12F Vercel Frontend Deployment Preparation & Production Configuration Audit: verified `npm ci`, `0` audit vulnerabilities, lint/24 tests/build, `dist/` secret/sourcemap scan, CORS/cookie readiness & Vercel runbook | Phase 12F Vercel Prep |
| 0.12.7 | 2026-12-26 | Phase 12G Secure Backend Connectivity & Production API Readiness: eliminated production `localhost` fallback (`vite.config.ts`/`env.ts`), hardened backend production CORS & security headers, assessed tunnel vs reverse proxy & CSP | Phase 12G Connectivity |
| 0.12.8 | 2026-12-26 | Phase 12H Deployment Decision Gate & Final Readiness Runbook: verified Cloudflare Tunnel vs Reverse Proxy options, domain/cookie compatibility (`app.` vs `*.vercel.app`), owner decision gate & 14-step deployment runbook | Phase 12H Decision Gate |
| 0.13.0 | 2026-12-26 | Phase 13A Secure Outbound Tunnel Implementation Preparation & Preflight: Option B Cloudflare Tunnel architecture, official prerequisites, Windows host readiness audit, example `cloudflared` template, DNS/Vercel/recovery docs | Phase 13A Tunnel Prep |
| 0.13.1 | 2026-12-26 | Phase 13B PostgreSQL Network Exposure Remediation & Local Security Verification: PG17 config/SQL runtime audit, `pg_hba.conf` review, storage integrity check & owner approval package for `listen_addresses = 'localhost'` | Phase 13B PG17 Remediation Pkg |
| 0.13.2 | 2026-12-26 | Phase 13C PostgreSQL Localhost Binding Remediation & Verification: created `tenderlens_app` non-superuser role (`test_db_role_privileges.py`), verified `37/37` backend & `32/32` frontend tests; `postgresql.conf` `listen_addresses` remediation `BLOCKED` on `IS_ADMIN=False` | Phase 13C Role & Preflight |
| 0.13.3 | 2026-12-26 | Phase 13D Post-Remediation Security Verification & Deployment Readiness Audit: independently verified `listen_addresses = 'localhost'` (`127.0.0.1:5432`, `[::1]:5432` only), `tenderlens_app`, `37/37` backend & `33/33` frontend tests, and `docs/phase13d/` audit package | Phase 13D Post-Remediation |
| 0.13.4 | 2026-12-26 | Phase 13E Deployment Configuration Reconciliation, Git Audit & Backup Clarification: reconciled root `vercel.json` (`D-009` conflict, recommend removal), validated `env.ts`/`api-env.test.ts`, confirmed `postgresql.conf.backup-20261226-130554`, and delivered `docs/phase13e/` | Phase 13E Reconciliation |
| 0.14.0 | 2026-12-26 | Phase 14A Vercel Multi-Service Architecture, Cloud DB & Private Object Storage Planning: evaluated Vercel Services (`frontend` + `backend`), Neon/Supabase/Prisma/Aurora, R2/Vercel Blob/S3/Supabase Storage, 4.5 MB serverless payload limit & Phases 14B–14G roadmap (`docs/phase14a/`) | Phase 14A Cloud Plan |
| 0.14.1 | 2026-12-26 | Phase 14B Vercel Multi-Service Configuration & Local Integration Validation: added `test_vercel_services_config.py`, verified `app.main:app` import, `/api/v1` frontend build, `38/38` backend & `33/33` frontend tests (`docs/phase14b/`) | Phase 14B Vercel Config |
| 0.14.2 | 2026-12-26 | Phase 14B.1 Vercel Services Build Failure & Warning Remediation: defaulted production `resolveApiBaseUrl` to same-origin `/api/v1` in `env.ts`, verified `npm run build` without env injection, and documented static/npm/ESLint/esbuild warnings (`docs/phase14b1/`) | Phase 14B.1 Build Fix |
| 0.14.3 | 2026-12-26 | Phase 14B.2 Backend CI & Docker Verification Diagnosis: identified failing run `51932244054` (`backend-ci` Step #6, `docker-verify` Step #5); blocked on `403 Forbidden` log access (`docs/phase14b2/`) | Phase 14B.2 CI Blocked |
| 0.14.4 | 2026-12-26 | Phase 14B.3 Missing Storage Package Remediation: anchored `/storage/` & `/uploads/` in `.gitignore`/`.dockerignore`, added `backend/.dockerignore`, `test_packaging_integrity.py`, and CI package checks (`39/39` backend, `33/33` frontend) | Phase 14B.3 Packaging Fix |
| 0.14.5 | 2026-12-26 | Phase 14B.4–14B.5 CI Verification & Closure Audit: `docker-verify` & `frontend-ci` confirmed `success` on `90a59c4` (run `51944038737`); `backend-ci` Step #9 `Run Pytest suite` failed (`403 Forbidden` on log download, `docs/phase14b5/`) | Phase 14B.5 Closure Blocked |
| 0.14.6 | 2026-12-26 | Phase 14B.6 `APP_ENV` Test Isolation Fix: isolated `test_default_dev_settings_load` & `test_production_rejects_default_secret` via `monkeypatch.delenv` (`test_config.py`), verified `8/8` under `APP_ENV=test`, `40/40` backend & `33/33` frontend (`docs/phase14b6/`) | Phase 14B.6 CI Prep |
| 0.14.7 | 2026-12-26 | Phase 14C.0 Cloud PostgreSQL & Private Object Storage Evaluation: verified Neon vs Supabase/Aurora & R2 vs Vercel Blob/S3 pricing, compatibility audit, `D-010` backup/migration plan & Owner Decision Register (`docs/phase14c0/`) | Phase 14C.0 Cloud Eval |
| 0.14.8 | 2026-12-26 | Phase 14C.0.1 Final Cloud Provider Selection & Budget Gate: verified R2 location hints/jurisdictions & Vercel `bom1`/`fra1` regions, lowest-cost `D-010` plan (Neon Launch + encrypted R2 dumps), `~$31–$47/mo` budget (`docs/phase14c01/`) | Phase 14C.0.1 Decision Gate |

## Versioning & Documentation Rules
- **Project versioning:** Semantic Versioning (`MAJOR.MINOR.PATCH`). Pre-1.0 (`0.x.y`) is used during baseline and MVP development.
- **Documentation updates:** Any change to scope, architecture, data dictionary, API contracts, security rules, or prompt schemas must update the affected document, record an entry in `decision-log.md` (if architectural/scope), and append a row in `change-log.md`.

## Change request template
- Change ID:
- Requester:
- Description:
- Reason:
- Affected requirements:
- Schedule impact:
- Security/privacy impact:
- Decision:
- Date:
