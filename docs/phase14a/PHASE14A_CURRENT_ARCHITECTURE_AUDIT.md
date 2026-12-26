# Phase 14A — Current Architecture Audit

**Date:** 2026-12-26  
**Git Baseline:** `main...origin/main` at `d2707cb`

## 1. Backend (`backend/`)
- **Entrypoint:** `app/main.py` exports `app = create_app()`, mounting `api_router` at `/api/v1` (valid from `backend/` root without Windows-specific paths or manual Uvicorn).
- **Dependencies (`requirements.txt`):** 15 lightweight packages (`fastapi`, `uvicorn[standard]`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `pydantic`, `pydantic-settings`, `email-validator`, `argon2-cffi`, `PyJWT`, `pymupdf`, `python-multipart`, `pytest`, `httpx`, `ruff`). Zero `pytesseract`/`tesseract`/`torch` binaries.
- **Session (`app/db/session.py`):** `create_engine(_settings.DATABASE_URL, pool_pre_ping=True, pool_size=5, max_overflow=10)`.
- **Storage (`app/services/storage/`):** Clean `StorageAdapter` ABC (`base.py`) + `LocalStorageAdapter` (`local.py`) injected via `_get_storage()` in `document_service.py`.
- **Background Jobs:** Zero `BackgroundTasks` or `asyncio.create_task`; PDF extraction (`pymupdf`) and DOCX OOXML export (`zipfile`) run request-scoped.

## 2. Source Database Row Counts (`tenderlens`, Safe Aggregate Only)
- `alembic_version`: `1` (`0007_phase10_proposal_workspace`)
- `companies`: `1`, `company_memberships`: `1`, `users`: `1`
- Remaining 18 tables: `0`

## 3. Frontend (`frontend/`)
- React 18 + TypeScript + Vite 6 SPA (`dist/`).
- `env.ts` accepts both `https://<domain>/api/v1` and same-origin `/api/v1` in production builds; refuses missing/`http://`/`localhost` URLs.
