# Phase 11 API Test Report

## Summary
All `/api/v1` route groups were verified via `TestClient` against live PostgreSQL `tenderlens_test`:
- **Health & Auth:** `/health`, `/auth/register`, `/auth/login`, `/auth/me`, `/auth/logout` (`200`/`201`/`401`/`422`).
- **Company & Documents:** `/company/profile`, `/company/{id}/profile` (`403` cross-tenant), `/company/projects`, `/company/documents` (`POST`, `GET`, `GET /{id}`, `GET /{id}/pages`, `PATCH /{id}/validity`, `POST /{id}/reprocess`, `DELETE /{id}`).
- **Tenders & AI Analysis:** `/tenders` (`POST`, `GET`, `PATCH`, `POST /archive`, `DELETE`), `/tenders/{id}/documents*`, `/tenders/{id}/analyze` (`503` under `ADR-007` Proposed), `/tenders/{id}/requirements*`.
- **Compliance:** `/requirements/{id}/candidates`, `/requirements/{id}/evidence*`, `/requirements/{id}/compliance`, `/requirements/{id}/audit-history`, `/tenders/{id}/compliance`.
- **Assistant & Proposals:** `/tenders/{id}/conversations`, `/conversations/{id}*`, `/tenders/{id}/retrieve`, `/tenders/{id}/proposal*`, `/tenders/{id}/proposal/export`.
- **Negative Cases Verified:** Invalid UUIDs (`422`), malformed JSON (`422`), stale `edit_version` (`409`), incomplete `Reviewed` guard (`422`), cross-tenant IDOR (`403`/`404`).
