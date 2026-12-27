# TenderLens AI — Vercel Architecture Decision

**Status:** Recommended Architecture Selected Locally; External Provisioning Pending Owner Approval.

## 1. Options Evaluated
| Option | Description | Verdict | Rationale |
|---|---|---|---|
| **Option A / C (Selected)** | **Vercel Services** (React/Vite frontend + FastAPI Python runtime on one Vercel project) + **Neon PostgreSQL 17** + **Backblaze B2 Private S3 Storage** | **SELECTED** | Zero rewrite of Python/FastAPI/SQLAlchemy/Alembic/PyMuPDF; preserves all 56 backend tests + 45 frontend tests; same-origin `/api/v1` cookies; $0/month academic pilot. |
| **Option B** | Rewrite FastAPI backend into Next.js API routes | **REJECTED** | High rewrite cost across 16 models, PyMuPDF PDF extraction, compliance engine, DOCX generator, and auth; introduces unnecessary regression risk with no technical gain. |

## 2. Target Architecture Diagram

```text
                    USER (Browser)
                          │  HTTPS (Same-Origin)
                          ▼
             VERCEL SERVICES PROJECT (tenderlens-ai)
             ┌────────────┴────────────┐
             ▼                         ▼
   Frontend Service (Vite)    Backend Service (FastAPI / Python 3.12)
   Routes: /(.*)              Routes: /api/(.*) -> /api/v1/*
   VITE_API_BASE_URL=/api/v1  NullPool (VERCEL=1) + S3StorageAdapter
                                       │
                    ┌──────────────────┴──────────────────┐
                    ▼                                     ▼
         Neon PostgreSQL 17                     Backblaze B2 (Private Bucket)
    (Pooled runtime + Direct DDL)               (s3v4, presigned GET/PUT URLs)
```

## 3. Key Technical Decisions & Platform Limits
- **Vercel Python Runtime:** Uses root `vercel.json` Services (`backend` -> `app/main.py`, `frontend` -> `dist`). `backend/.vercelignore` excludes `.venv/`, `tests/`, and `storage/` to stay well under the 500 MB Python bundle limit.
- **Database:** `backend/app/db/session.py` automatically switches to `NullPool` when `VERCEL=1`. Alembic uses `DIRECT_DATABASE_URL`.
- **Storage:** `S3StorageAdapter` with Backblaze B2 Free (10 GB, no credit card) replaces `LocalStorageAdapter` in production (`STORAGE_BACKEND=s3`). Vercel Blob was not chosen as primary because it lacks an official Python SDK.
- **PDF Upload Limit (4.5 MB):** Vercel Functions enforce a 4.5 MB request-body limit. PDFs ≤ 4.5 MB work directly via `/api/v1`; PDFs > 4.5 MB require direct browser-to-B2 presigned `PUT` upload (`S3StorageAdapter.generate_presigned_upload_url`).
- **Execution Duration:** Fluid compute supports up to 300s on Hobby, sufficient for synchronous PyMuPDF extraction on typical tender PDFs.
- **Rollback:** Keep local Windows PostgreSQL 17, `LocalStorageAdapter`, and `scripts/start_local_pilot.ps1` intact until laptop-independence acceptance passes.
