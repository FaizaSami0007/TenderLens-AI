# Phase 11 Performance & Reliability Report

## Measured Local Latencies (`tests/test_phase11_qa.py`)
- `GET /api/v1/tenders/{id}/retrieve` (lexical `tsvector` + on-demand chunking): **87.5 ms**
- `POST /api/v1/tenders/{id}/proposal` (13-section initialization + v1 snapshot): **113.2 ms**
- `GET /api/v1/tenders/{id}/proposal/export` (OOXML `.docx` build + stream): **40.8 ms**

## Concurrency & Failure Recovery
- Optimistic locking (`expected_edit_version`) rejects stale concurrent section edits with `409 EDIT_CONFLICT` (`test_proposals.py`).
- Provider `503` / exception failures in Tender Assistant roll back before persisting messages, preventing duplicate user messages (`test_assistant.py`).
- Database health check (`/api/v1/health`) returns structured `503` degraded status when DB connectivity fails (`test_health.py`).
