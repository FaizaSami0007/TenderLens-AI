# Background Processing Architecture (`ADR-003`)

## 1. State Machine
`Uploaded` → `Queued` → `Validating` → `Extracting` → `Analyzing` → `Validating Results` → `Completed` / `Failed`

## 2. Job Lifecycle & Persistence
- **Creation:** `POST /api/v1/tenders/{tender_id}/analyze` checks for an active job on `tender_document_id` (enforced by partial unique index `uq_active_job_per_doc`). If none exists, creates an `analysis_jobs` row (`Queued`, `progress_pct = 0`), dispatches via `JobRunner`, and returns `202 Accepted` with `job_id`.
- **Polling:** `SCR-08` polls `GET /api/v1/tenders/{tender_id}/jobs/{job_id}` every 2–3 seconds. Because state lives in PostgreSQL, users can close the browser and return later to see current progress or results.
- **Timeouts & Retries:**
  - Each Gemini API call has a `60s` timeout and up to `2` bounded retries with exponential backoff on `429` rate limits (`ERR-012`) or malformed JSON (`ERR-013`).
  - Total job wall-clock timeout: `10 minutes`. On server restart, any orphaned `Extracting`/`Analyzing` jobs older than 10 minutes are transitioned to `Failed` so users can click `"Retry Analysis"`.
- **Failure Safety (`BR-011`):** Failures record `error_code` and safe `error_message` on `analysis_jobs`, preserve the uploaded PDF, and never leave partial/unvalidated requirements.
