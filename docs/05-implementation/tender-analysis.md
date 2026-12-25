# Tender Analysis & Requirements Review (`Phase 7`)

## 1. Analysis Lifecycle (`analysis_jobs` & `ai_analysis_history`)
- Job states: `queued`, `processing`, `completed`, `completed_with_warnings`, `failed`, `cancelled`.
- Concurrent active jobs on the same `tender_document_id` are blocked (`409 ANALYSIS_ALREADY_RUNNING`).
- **Retry Preservation:** If a retry fails or returns invalid output, earlier validated requirements are preserved intact; only unreviewed `Pending Review` items for that document are replaced upon a successful run.
- **Provider Gate (`ADR-007`):** Because `ADR-007` (`gemini-2.5-flash`) is still `Proposed` and `GEMINI_API_KEY` is unconfigured, `UnconfiguredAIProvider` raises `503 AI_PROVIDER_NOT_APPROVED` and logs the failed job/history cleanly rather than faking AI output.

## 2. Human Review (`PATCH /api/v1/requirements/{id}`)
- Extracted requirements enter `review_status = 'Pending Review'`.
- Only authenticated `Company Admin`, `Tender Officer`, or `Reviewer` users can transition requirements to `Confirmed`, `Edited`, `Ambiguous`, or `Rejected` with `reviewed_by` and `reviewed_at` recorded.
