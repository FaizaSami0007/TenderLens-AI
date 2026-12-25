# Document Management Implementation (`Phase 6`)

## 1. Architecture & Storage Boundaries
- **Storage Abstraction (`backend/app/services/storage/`):**
  - `StorageAdapter` (`base.py`): defines `save_file`, `read_file`, `delete_file`, and `exists`.
  - `LocalStorageAdapter` (`local.py`): stores files privately under `UPLOAD_DIR` (`./storage/uploads`, outside `frontend/`), rejects path traversal, writes atomically via `tempfile.mkstemp` + `os.replace`, and uses server-generated UUID storage keys (`companies/{company_id}/{context}/{uuid4}.pdf`).
  - Production S3/R2 adapter remains deferred (`ADR-008`).

## 2. Server-Side PDF Upload Validation (`backend/app/services/documents/validator.py`)
- Rejects non-`.pdf` extensions, empty files, files exceeding `MAX_UPLOAD_MB` (`20 MB` default), non-PDF declared MIME types, missing `%PDF-` magic bytes, path-traversal filenames, password-protected PDFs, and corrupt PDFs.
- Computes `SHA-256` checksum and prevents accidental duplicate uploads within the same company (or same tender) without blocking identical checksums across different companies.
- Note: Malware scanning is not implemented in MVP (residual risk documented).

## 3. Document Processing Lifecycle & Endpoints
- `processing_status` states: `uploaded` → `queued` → `processing` → `completed` / `completed_with_warnings` / `failed` → `deleted`.
- Endpoints implemented under `/api/v1`:
  - `POST/GET /api/v1/company/documents`, `GET /api/v1/company/documents/{id}`, `GET /api/v1/company/documents/{id}/pages`, `POST /api/v1/company/documents/{id}/reprocess`, `DELETE /api/v1/company/documents/{id}`
  - `POST/GET /api/v1/tenders/{tender_id}/documents`, `GET /api/v1/tenders/{tender_id}/documents/{id}`, `GET /api/v1/tenders/{tender_id}/documents/{id}/pages`, `POST /api/v1/tenders/{tender_id}/documents/{id}/reprocess`, `DELETE /api/v1/tenders/{tender_id}/documents/{id}`
- **Frontend Integration:** `CompanyDocumentsPage` (`/company/documents`) is live; Tender Upload UI (`/tenders/upload`) remains an honest placeholder until Tender Workspace CRUD is implemented.
