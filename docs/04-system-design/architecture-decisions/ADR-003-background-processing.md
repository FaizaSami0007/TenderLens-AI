# ADR-003: Background Processing — DB-Backed Job State + Lightweight Worker / BackgroundTasks

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
PDF extraction, OCR, and Gemini AI analysis can take 10–90+ seconds. HTTP requests must return immediately (`<= 3 s`), persist job progress (`Queued → Validating → Extracting → Analyzing → Validating Results → Completed / Failed`), prevent duplicates, and survive page navigation.

## 2. Alternatives Considered
1. **Synchronous HTTP request:** Blocks connection, hits Render/proxy timeouts (30–60s). Rejected.
2. **FastAPI `BackgroundTasks` + PostgreSQL `analysis_jobs` table:** Zero extra infrastructure (no Redis), persists state in DB, works on single-instance Render free/starter tier. Risk: in-process task is interrupted if server restarts mid-job.
3. **Celery / RQ + Redis Worker:** Robust retries and separate worker process, but adds Redis hosting cost and ops complexity.

## 3. Recommendation & Consequences
Adopt **PostgreSQL-persisted `analysis_jobs` state machine + FastAPI `BackgroundTasks` (via an abstract `JobRunner` interface)** for MVP, with a clean upgrade path to a Redis/worker queue if needed.
- **Consequences:** All job states (`Queued`, `Validating`, `Extracting`, `Analyzing`, `Validating Results`, `Completed`, `Failed`) live in PostgreSQL, so users can leave and return (`SCR-08`). Duplicate active jobs per `tender_document_id` are blocked via DB check. Stale `Extracting`/`Analyzing` jobs older than a timeout (e.g., 10 min) on startup are marked `Failed` with `"Retry Analysis"` available.
- **Human Approval:** Required at Milestone Gate `G3`.
