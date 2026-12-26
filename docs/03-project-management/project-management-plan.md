# 03 — Project Management Plan

## 1. Delivery approach
Use an incremental, milestone-based approach. Complete and approve requirements and HCI design before substantial implementation. Deliver a thin, working vertical slice before adding advanced AI capabilities.

## 2. Work breakdown structure
| WBS | Work package | Main outputs |
|---|---|---|
| 0 | Project initiation | Charter, scope, assumptions, stakeholders |
| 1 | Requirements analysis | SRS, use cases, acceptance criteria |
| 2 | Project planning | WBS, schedule, risks, change log |
| 3 | UX/HCI design | Personas, task flows, wireframes, design system |
| 4 | Architecture and data | Architecture, ERD, data dictionary, API contracts |
| 5 | Backend foundation | FastAPI setup, auth, database, migrations |
| 6 | Frontend foundation | App shell, navigation, responsive components |
| 7 | Document pipeline | Upload, storage, extraction, OCR fallback |
| 8 | AI extraction | Prompt versions, schema validation, source references |
| 9 | Matching and compliance | Evidence linking, statuses, review workflow |
| 10 | Q&A and bid workspace | Retrieval-grounded answers and editable drafts |
| 11 | QA and security | Functional, AI, usability and security tests |
| 12 | Deployment and handover | Deployment, user guide, report, demo |

## 3. Dependencies
Requirements → UX flows → architecture/data/API design → backend/frontend foundation → upload/extraction → AI extraction → matching/compliance → Q&A/drafts → QA → deployment.

## 4. Milestone gates
- **G0 — Phase 0 baseline:** repository audited, environment recorded, security & governance baselines established.
- **G1 — Scope & SRS approved:** charter, finalized SRS, MVP scope, use cases, business rules, and RTM reviewed (Phase 1 deliverable).
- **G2 — UX & HCI design approved:** design system, IA, 20 screen specs, 12 wireframes, responsive/accessibility specs, and usability test plan reviewed (Phase 2 deliverable).
- **G3 — Architecture approved:** 10 ADRs, 16-entity ERD/PostgreSQL schema, `/api/v1` contracts, security & threat model reviewed (Phase 3 deliverable).
- **G4 — Backend foundation (Closed — PASS):** FastAPI, 16 SQLAlchemy models, live PostgreSQL 17 Alembic migration, Argon2id/JWT auth, tenant isolation & 16/16 pytest verified (Phase 4 / 4A deliverable).
- **G4b — Frontend foundation (Closed — PASS):** React/TS/Vite, Design System, AppShell, Auth UI, Dashboard, Company Profile & 14/14 Vitest + build verified (Phase 5 deliverable).
- **G4c — Document management & PDF extraction (Closed — PASS):** StorageAdapter, PDF validation, PyMuPDF 1-based page extraction, Alembic 0002, Company Documents UI & 22/22 pytest + 18/18 Vitest verified (Phase 6 deliverable).
- **G4d — Tender workspace & AI extraction architecture (PASS WITH ISSUES):** Tender CRUD, OCR semantics fix, Alembic 0003, provider-independent AI extraction/validation, Tender Library/Detail UI verified; live Gemini execution paused pending `ADR-007` approval (Phase 7 deliverable).
- **G5 — Evidence matching & compliance center (Closed — PASS):** Deterministic candidate matching, BR-004/BR-005 enforcement, append-only `compliance_audit_history`, Alembic 0005, Compliance Center UI & 29/29 pytest + 21/21 Vitest verified (Phase 8 deliverable).
- **G5b — Source-grounded tender assistant & RAG Q&A (PASS WITH ISSUES):** `DocumentChunker`, PostgreSQL `tsvector` retrieval, `SourceCitationValidator`, Alembic 0006, Tender Assistant UI & 31/31 pytest + 23/23 Vitest verified; live Gemini generation paused pending `ADR-007` approval (Phase 9 deliverable).
- **G6 — Bid preparation & proposal drafting (Closed — PASS):** Deterministic 13-section drafting, Compliance Response Matrix, immutable snapshots/restore, private `.docx` export, Alembic 0007, Proposal Workspace UI & 32/32 pytest + 24/24 Vitest verified (Phase 10 deliverable).
- **G6b — System-wide QA & release readiness (PASS WITH ISSUES):** E2E, IDOR/security, DOCX OOXML/CRC, latency, 33/33 pytest & 24/24 Vitest verified; `ADR-007` remains Proposed and live Chrome/Word visual checks deferred (Phase 11 deliverable).
- **G7 — Deployment preparation & handover (PASS WITH ISSUES):** `Dockerfile`, `.dockerignore`, `.env.production.example`, `vercel.json`, `.github/workflows/ci.yml`, `scripts/smoke_test.py` & `docs/08-deployment/` handover complete; cloud staging/prod cutover awaits owner approvals (`ADR-007`, `ADR-008`, hosting credentials) (Phase 12 deliverable).
- **G7a — Deployment blocker resolution & staging readiness (PASS WITH ISSUES):** Upgraded `react-router-dom` to `^7.18.8` (`0` prod `npm audit` vulnerabilities), verified isolated `pg_dump`/`pg_restore` (`22` tables, `93,313` bytes), and confirmed 33/33 pytest + 24/24 Vitest; Docker build & external owner approvals remain pending (Phase 12A deliverable).
- **G7b — Owner decision gate & controlled release planning (PASS WITH ISSUES):** Audited all `8` dev-only `npm audit` advisories, produced `D-007`–`D-010` Owner Decision Register and 18-item Release-Readiness Matrix; staging deployment remains unauthorized pending owner approvals and infrastructure (Phase 12B deliverable).
- **G7c — Approved architecture finalization & pre-staging verification (PASS WITH ISSUES):** Formalized `ADR-007` (`D-007` deterministic-only), `ADR-008` (`D-008` single-instance persistent disk), `D-009` (Vercel+Render+PG17), `D-010` (24h/2h/30d), cleared all `npm audit` vulnerabilities (`0` total), verified Render/Vercel docs; cloud staging remains unprovisioned and unauthorized (Phase 12C deliverable).
- **G7d — Container verification & staging authorization package (PASS WITH ISSUES):** Added CI `docker-verify` job & `npm audit` gate (`.github/workflows/ci.yml`), read-only `scripts/check_storage_integrity.py`, backup automation design, and staging runbook; local Docker build `NOT EXECUTED` and cloud staging unprovisioned (Phase 12D deliverable).
- **G7e — Owner-managed backend architecture & Vercel adaptation (PASS WITH ISSUES):** Revised `D-009` to Vercel frontend + owner-managed FastAPI + PostgreSQL 17 + private host disk, assessed HTTPS/tunnel/local access options, Windows vs Linux hosting, backup/recovery, and regression suites; no public exposure or deployment executed (Phase 12E deliverable).
- **G4 — Vertical slice works:** upload → extract → display source-linked requirements.
- **G5 — Core workflow works:** evidence matching and compliance review.
- **G6 — Quality gate:** test evidence, usability findings and security checks reviewed.
- **G7 — Release gate:** deployment verified, documentation and demo ready.

## 5. Roles
For an individual student project, the student is project manager, analyst, designer, developer and tester. Instructor/supervisor acts as academic reviewer. Test participants provide usability feedback.

## 6. Risk register
| ID | Risk | Probability/impact | Mitigation |
|---|---|---|---|
| R1 | AI extracts incorrect or incomplete requirements | High/High | Source citations, schema validation, manual review and test corpus |
| R2 | Scanned PDFs cannot be parsed | Medium/High | Detect low-text pages; OCR fallback; disclose OCR uncertainty |
| R3 | Sensitive company data exposure | Medium/High | Private storage, authorization, secret management, minimal logging |
| R4 | AI provider outage or rate limits | Medium/Medium | Retry policy, clear failure state, bounded requests |
| R5 | Scope grows beyond semester capacity | High/High | MoSCoW priorities and milestone gates |
| R6 | Regulatory rules are conflated | Medium/High | Store authority/jurisdiction per tender; avoid legal determinations |
| R7 | Generated proposal contains fabricated claims | Medium/High | Ground drafts in verified profile facts; flag missing inputs |
| R8 | Poor usability | Medium/Medium | Task-based usability testing and iterative refinement |
| R9 | Git CLI unavailable in local environment | High/Medium | Install Git for Windows and initialize local `main` branch before Phase 1 |

## 7. Change management
Every change request records: ID, requester, description, reason, affected requirements, schedule/security/data impact, decision and date.

## 8. Definition of done
A feature is done when acceptance criteria pass, relevant tests pass, loading/empty/error states exist, authorization is checked, UI is usable and responsive, and documentation is updated.

## 9. Phase 12F — Vercel Frontend Preparation Status
- **Status:** Prepared and verified locally (`npm ci`, `0` npm audit vulnerabilities, `npm run lint`, `24/24` frontend tests, `npm run build` with `0` source maps and `0` secret strings).
- **Boundary:** No Vercel project was created and no frontend or backend deployment was performed. Target architecture remains Vercel frontend + owner-managed FastAPI backend + owner-managed PostgreSQL 17 + private persistent disk (`D-007`–`D-010`).

## 10. Phase 12G — Secure Backend Connectivity & Production API Readiness
- **Status:** **PASS WITH ISSUES** (locally prepared and verified; remote connectivity method, API hostname, and final CSP `connect-src` remain owner-controlled).
- **Key Hardening:** Production frontend builds now fail fast if `VITE_API_BASE_URL` is missing, non-HTTPS, or `localhost`; backend `APP_ENV=production` rejects wildcard/HTTP/localhost `FRONTEND_ORIGIN` and attaches security headers.

## 11. Phase 12H — Deployment Decision Gate & Final Readiness Runbook
- **Status:** **PASS WITH ISSUES** (decision package and 14-step deployment runbook complete; awaiting owner decisions `OG-01`–`OG-03` before any external provisioning or deployment).

## 12. Phase 13A — Cloudflare Tunnel Preparation & Preflight
- **Status:** **PASS WITH ISSUES** (Option B Cloudflare Tunnel architecture, official prerequisites, Windows host audit, example `cloudflared` template, DNS/domain plan, and recovery checklist complete; no tunnel or external resource provisioned).

## 13. Phase 13B — PostgreSQL Network Exposure Remediation & Local Security Verification
- **Status:** **PASS WITH ISSUES** (PostgreSQL 17 audit, `pg_hba.conf` review, storage integrity check, and owner-ready `listen_addresses = 'localhost'` remediation/rollback package complete; change not yet applied pending owner approval).

## 14. Phase 13C — PostgreSQL Localhost Binding Remediation & Verification
- **Status:** **BLOCKED** for `postgresql.conf` localhost binding (`IS_ADMIN=False` in shell; requires owner-run elevated PowerShell); `tenderlens_app` non-superuser role and full regression (`37/37` backend, `32/32` frontend) verified.

## 15. Phase 13D — Post-Remediation Security Verification & Deployment Readiness Audit
- **Status:** **PASS WITH ISSUES** (Owner-executed `listen_addresses = 'localhost'` verified via config, SQL, and `netstat`; `tenderlens_app` verified; `37/37` backend and `33/33` frontend tests passed; awaiting owner external provisioning and `vercel.json` architecture reconciliation).

## 16. Phase 13E — Deployment Configuration Reconciliation & Git Change Audit
- **Status:** **PASS WITH ISSUES** (Confirmed root `vercel.json` conflicts with `D-009` and recommended removal; verified `env.ts`/`api-env.test.ts` changes valid; verified `postgresql.conf.backup-20261226-130554` exists; `37/37` backend and `33/33` frontend tests passed).

## 17. Phase 14A — Vercel Multi-Service Architecture, Cloud DB & Private Storage Planning
- **Status:** **PASS WITH ISSUES** (Completed repository audit, Vercel Services design, Neon/Supabase/Prisma/Aurora comparison, R2/Vercel Blob/S3/Supabase Storage comparison, 4.5 MB serverless limit analysis, cost model, and 14B–14G roadmap; awaiting owner provider/region decisions).

## 18. Phase 14B — Vercel Multi-Service Configuration & Local Integration Validation
- **Status:** **PASS WITH ISSUES** (Validated root `vercel.json` Services config via `test_vercel_services_config.py`, FastAPI `app.main:app` import, same-origin `/api/v1` frontend build, `38/38` backend & `33/33` frontend tests; `vercel dev` not executed because Vercel CLI is not installed and `npx vercel` timed out).

## 19. Phase 14B.1 — Vercel Build Failure & Warning Remediation
- **Status:** **PASS WITH ISSUES** (Resolved production `VITE_API_BASE_URL` build failure via same-origin `/api/v1` default in `env.ts`; verified `npm run build` succeeds without env injection; classified FastAPI static, `cache-dir`, `eslint@9.39.5`, and `esbuild@0.25.12` warnings).

## 20. Phase 14B.2 — Backend CI & Docker Verification Diagnosis
- **Status:** **BLOCKED** (Identified failing run `51932244054` at `backend-ci` Step #6 `Run Ruff lint` and `docker-verify` Step #5 `Verify dynamic PORT startup and /api/v1/health endpoint`; job logs returned `403 Forbidden` unauthenticated, awaiting owner-provided logs before modifying CI).

## 21. Phase 14B.3 — Missing Storage Package & CI Packaging Remediation
- **Status:** **PASS WITH ISSUES** (Fixed unanchored `storage/` in `.gitignore`/`.dockerignore` that excluded `backend/app/services/storage/`, added `backend/.dockerignore` and `test_packaging_integrity.py`, verified `39/39` backend and `33/33` frontend tests locally; awaiting owner push to confirm remote `backend-ci` and `docker-verify` pass).

## 22. Phase 14B.4–14B.5 — CI Verification & Phase 14B Closure
- **Status:** **BLOCKED** (On run `51944038737` / commit `90a59c4`, `docker-verify` and `frontend-ci` are `success` and `backend-ci` Steps #1–#8 passed, while Step #9 `Run Pytest suite` failed; raw job logs returned `403 Forbidden` unauthenticated, awaiting owner-provided Pytest failure output).

## 23. Phase 14B.6 — `APP_ENV` Test Isolation Fix & CI Closure Prep
- **Status:** **PASS WITH ISSUES** (Fixed `test_default_dev_settings_load` and `test_production_rejects_default_secret` OS env leakage in `test_config.py` using `monkeypatch.delenv`, verified `8/8` config tests under `APP_ENV=test` + `40/40` backend + `33/33` frontend; awaiting owner push to confirm all 3 CI jobs green).

## 24. Phase 14C.0 — Cloud PostgreSQL & Private Object Storage Evaluation
- **Status:** **PASS WITH ISSUES** (Phase 14B closed green on GitHub Actions run #20 / `2cd8b3c`; evaluated Neon/Supabase/Aurora and R2/Vercel Blob/S3/Supabase Storage with current pricing, compatibility audit, `D-010` backup strategy, and Owner Decision Register `PENDING OWNER APPROVAL`).

## 25. Phase 14C.0.1 — Final Cloud Selection, Budget & Decision Gate
- **Status:** **PASS WITH ISSUES** (Finalized Neon Launch + daily encrypted `pg_dump` in R2 for lowest-cost `D-010` compliance, `ap-south-1`/`bom1`/`apac` co-location, `~$31–$47/mo` small-prod budget, and 14C.1/14D/14E scope; all 8 decisions `PENDING OWNER APPROVAL`).

## 26. Phase 14C.0.2 — Zero-Cost Cloud Selection, Free-Tier Validation & Decision Revision
- **Status:** **PASS WITH ISSUES** (Validated `$0/mo` academic pilot using Neon Free, Cloudflare R2 Free Allowance [card on file required], and Vercel Hobby [non-commercial only, 4.5 MB body limit requiring direct-to-R2 presigned uploads]; documented D-010 6h PITR gap and updated `PHASE14C01_OWNER_APPROVAL_REGISTER.md`; all 10 decisions `PENDING OWNER APPROVAL`).

## 27. Phase 14C.0.3 — Zero-Billing-Risk Cloud Architecture & Provider Re-evaluation
- **Status:** **PASS** (Rejected Cloudflare R2 as `REJECTED — BILLING RISK` due to mandatory payment card; selected **Option A: Vercel Hobby + Neon Free + Backblaze B2 Free Tier [10 GB, no card, S3-compatible presigned PUT/GET for 20 MB PDFs, native versioning]** with **Option B: Self-Hosted Local** fallback; documented D-010 pilot posture; all 15 decisions in `PHASE14C03_ZERO_BILLING_RISK_DECISION_REGISTER.md` `PENDING OWNER APPROVAL`).

## 28. Phase 14C.0.4 — Final Zero-Billing-Risk Evidence Audit & Approval Gate
- **Status:** **PASS** (Independently verified Neon Free, Backblaze B2 Free [private buckets, `403` cap enforcement, mandatory lifecycle rule for versioned objects], and Vercel Hobby Services [`vercel.json` compatible, `4.5 MB` body limit]; documented combined cloud flow, self-hosted comparison, and D-010 pilot posture in `docs/phase14c04/`; all 16 decisions `PENDING OWNER APPROVAL`).

## 29. Phase 14C.0.5 — Final Owner Approval Gate, Safeguards & Phase 14C.1 Readiness
- **Status:** **PASS — APPROVAL-READINESS GATE** (Reconciled 14C.0.1–14C.0.4 registers, defined 5-stage explicit approval boundary, documented zero-billing safeguards, prepared WP1–WP8 Phase 14C.1 blueprint, rollback plan, and phase boundaries in `docs/phase14c05/`; Phase 14C.1 NOT started; all decisions `PENDING OWNER APPROVAL`).

## 30. Phase 14C.1A — Neon PostgreSQL 17 Code Preparation & Offline Verification
- **Status:** **PASS** (Separated `DATABASE_URL` and `DIRECT_DATABASE_URL`, added `NullPool`/`QueuePool` serverless `build_engine`, `/api/v1/health/live` & `/health/ready`, `OperationalError` -> `503 DATABASE_UNAVAILABLE`, Alembic `DIRECT_DATABASE_URL` resolution, `test_neon_db_readiness.py`, and `docs/phase14c1a/`; verified in Phase 14C.1A.1 with `ruff check app tests migrations` exit `0` and `47/47` full `pytest -q` passing against final working tree; zero cloud accounts/credentials/migrations executed).

## 31. Phase 14C.1B.0 — Neon Live Integration Authorization Readiness Assessment
- **Status:** **PASS — AUTHORIZATION READINESS COMPLETE** (Prepared 5-stage authorization matrix, Neon technical readiness & unverified assumptions, zero-billing precheck, secret-handling plan, 12-step live-integration runbook, rollback plan, and risk register in `docs/phase14c1b0/`; Phase 14C.1B NOT started; zero live Neon actions authorized or performed).

## 32. Phase 14C.1C — Vercel Frontend + Cloudflare Quick Tunnel + Local FastAPI + PG 17
- **Status:** **PASS — OFFLINE ADAPTATION & VERIFICATION COMPLETE** (Removed Neon & Backblaze B2 from active academic pilot scope while retaining historical ADRs; added `Cache-Control: no-store` on `/api/v1/*`, `test_tunnel_proxy_readiness.py`, `scripts/start_local_pilot.ps1`, and `docs/phase14c1c/`; verified `ruff` exit `0`, `49/49` backend `pytest`, frontend `eslint`/`tsc`/`33/33` Vitest/`vite build`; live `cloudflared` & Vercel deployment remain manual owner steps).

## 33. Phase 14C.1C.1 — Cloudflare Quick Tunnel Setup, Local Backend Preflight & Auth Verification
- **Status:** **PASS WITH ACTION REQUIRED** (Verified `postgresql-x64-17` running on `127.0.0.1:5432`, `127.0.0.1:8000` `/api/v1/health` `200`, auth/CORS/cookie readiness [`18/18` auth/health/proxy pytest, `33/33` Vitest], `winget` available, and `cloudflared` not yet installed; public tunnel **NOT STARTED** awaiting explicit owner approval and `uvicorn` restart).

## 34. Phase 14C.1C.2 — Authentication Continuity & Production Configuration Readiness
- **Status:** **PASS** (Implemented `POST /api/v1/auth/refresh` with `token_version` rotation/replay protection and production `Origin` CSRF check, added `apiClient.refresh()`, hardened `scripts/start_local_pilot.ps1` with `-Production` & `get_settings()` preflight, and verified `ruff` exit `0`, `51/51` backend `pytest`, frontend `eslint`/`tsc`/`33/33` Vitest/`vite build`; `cloudflared` & tunnel remain unstarted awaiting owner approval).

## 35. Phase 14C.1C.3–14C.1C.20 — Live Pilot Deployment, UX Cleanup & Academic Closure
- **Status:** **PASS WITH LIMITATIONS** (Installed `cloudflared 2026.12.2`, activated live Quick Tunnel + production FastAPI, aligned canonical CORS `https://tenderlens-ai-eight.vercel.app`, cleaned up Dashboard/Bid Workspace/Deadlines/Reports in `bad7163`, verified live bundle `index-CP-jALni.js` + all 13 SPA routes `200`, delivered `docs/academic-pilot-handover/` + `FINAL_ACCEPTANCE_AND_CLOSURE_REPORT.md`, and recommended release freeze at `bad7163`; 15-point owner Chrome checklist remains `NOT TESTED`).
