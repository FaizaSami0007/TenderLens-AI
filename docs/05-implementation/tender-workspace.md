# Tender Workspace Implementation (`Phase 7`)

## 1. Tender CRUD & Lifecycle
- Implemented in `backend/app/services/tenders/tender_service.py` and `backend/app/api/routes/tenders.py` under `/api/v1/tenders`.
- Supports `POST /tenders`, `GET /tenders` (search by title/reference, filter by status/authority/archived, sort by `created_at` or `submission_deadline`, pagination), `GET /tenders/{id}`, `PATCH /tenders/{id}`, `POST /tenders/{id}/archive`, and `DELETE /tenders/{id}`.
- **Integrity Rules:**
  - `authority` and `jurisdiction` are mandatory per tender (`BR-002`).
  - Tenders with active documents or `AIAnalysisHistory` cannot be hard-deleted (`409 TENDER_HAS_DEPENDENCIES`); use `/archive` instead.
  - Archived tenders cannot be edited or re-analyzed (`409 TENDER_ARCHIVED`).

## 2. Tender Document & OCR Semantics Fix
- Reuses Phase 6 `/api/v1/tenders/{tender_id}/documents*` endpoints without duplicating upload/storage code.
- **OCR Semantic Correction (`0003_ocr_semantics_phase7`):** Added truthful `ocr_status` (`not_required`, `ocr_required`, `ocr_attempted`, `ocr_completed`, `ocr_failed`) on `tender_documents` and `document_pages`. `ocr_used` remains `false` when OCR has not been executed.

## 3. Frontend Integration
- `TenderLibraryPage` (`/tenders`), `TenderUploadPage` (`/tenders/upload`), and `TenderDetailPage` (`/tenders/:tenderId` with `Overview`, `Documents`, `Analysis`, and `Requirements` tabs).
