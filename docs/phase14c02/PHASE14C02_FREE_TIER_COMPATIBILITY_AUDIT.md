# Phase 14C.0.2 — Free-Tier Compatibility Audit

## 1. Repository & Feature Matrix
Audited against `vercel.json`, `backend/app/core/config.py`, `backend/app/db/session.py`, `backend/app/services/storage/base.py`, `backend/app/services/documents/document_service.py`, and `backend/app/api/routes/`.

| TenderLens AI Capability | Free-Tier Status | Constraint / Required Phase 14C.1 Adaptation |
|---|---|---|
| **React + Vite Frontend** | **Compatible** | Already deployed via Vercel Services (`frontend/dist`) |
| **FastAPI Backend (`app/main.py`)** | **Compatible** | Already deployed via Vercel Services (`/api/(.*)` -> `backend`) |
| **Vercel Services Routing** | **Compatible** | Same-origin `/api/v1` avoids cross-origin cookie/CORS issues |
| **PostgreSQL 17 & SQLAlchemy 2.x** | **Compatible** | Use Neon `-pooler` URL for runtime (`pool_pre_ping=True` already enabled) |
| **Alembic Migrations** | **Compatible** | Must use Neon **direct (unpooled)** URL |
| **Private PDF Storage** | **Requires Phase 14C.1** | Replace `LocalStorageAdapter` with `R2StorageAdapter` implementing `StorageAdapter` |
| **20 MB Direct-to-Storage Uploads** | **Requires Phase 14C.1** | **Mandatory** due to Vercel Hobby's **4.5 MB** request body limit; use R2 presigned `PutObject` URLs |
| **Presigned Downloads** | **Requires Phase 14C.1** | Generate short-lived R2 `GetObject` URLs only after tenant membership check |
| **Tenant Isolation & Auth (JWT + HttpOnly Refresh)** | **Compatible** | Preserved; same-origin `/api/v1` keeps cookies first-party |
| **PyMuPDF Extraction (`extract_pdf_pages`)** | **Compatible (with care)** | Fetch PDF bytes from R2 into memory/temp buffer; keep within 300s timeout and 4 CPU-hr/mo budget |
| **Proposal DOCX Generation** | **Compatible** | Stream generated OOXML `.docx` (< 4.5 MB) or store in R2 and return presigned `GetObject` URL |
| **Deterministic Compliance Matching** | **Compatible** | Pure SQL/Python logic; low CPU footprint |
| **Source-Grounded Tender Retrieval (`tsvector`)** | **Compatible** | Uses PostgreSQL 17 GIN/tsvector; monitor Neon 1 GB storage cap |

## 2. Security Controls Preserved
- Private R2 bucket (no public bucket policy or public domain).
- Server-only R2 credentials (`R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_ENDPOINT_URL`) stored only in Vercel backend environment variables.
- No database or R2 secrets in frontend bundle.
- Authenticated tenant ownership verification before issuing any presigned PUT/GET URL.
- PDF magic-byte (`%PDF-`), size (`<= 20 MB`), and SHA-256 integrity checks preserved on upload completion.
- TLS enforced for Neon (`sslmode=require`) and R2 (`https://`).
