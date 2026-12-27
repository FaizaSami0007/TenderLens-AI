# Direct PDF Upload Implementation (Vercel 4.5 MB Bypass)

## 1. Architecture
- **Small PDFs (<= 4 MB):** `apiClient.uploadCompanyDocument` / `uploadTenderDocument` use standard `FormData` `POST` to `/api/v1/company/documents` or `/api/v1/tenders/{id}/documents`.
- **Large PDFs (> 4 MB, up to `MAX_UPLOAD_MB=20`):**
  1. Frontend calls `POST .../upload-url` (`DirectUploadInitRequest`).
  2. FastAPI validates auth (`Company Admin`/`Tender Officer`), PDF filename/MIME, file size, and `MAX_TOTAL_STORAGE_MB` quota, then generates a tenant-scoped `storage_key` (`companies/{company_id}/{context}/{uuid}.pdf`) and short-lived presigned `PUT` URL (`S3StorageAdapter.generate_presigned_upload_url`).
  3. Browser uploads directly to Backblaze B2 via `XMLHttpRequest` (`uploadFileToPresignedUrl`) with progress and `AbortSignal` cancellation.
  4. Frontend calls `POST .../complete`; FastAPI verifies `storage_key` tenant prefix, checks object existence, validates PDF magic bytes/checksum, deletes orphaned invalid objects, and idempotently persists the DB record + PyMuPDF extraction.
