# Document Storage Architecture (`ADR-008`)

## 1. Upload Validation Pipeline
1. **Extension & Content-Type Check:** Reject non-`.pdf` on tender upload (`ERR-001`); allow configured evidence types (`PDF`, `PNG`, `JPEG`, `DOCX`) on company evidence.
2. **Size Limit:** Stream-check size `<= MAX_UPLOAD_MB` (default `20 MB`), rejecting oversized payloads with `413` (`ERR-002`).
3. **Magic-Byte Verification:** Inspect file header (`%PDF-` for PDFs; PNG/JPEG/ZIP signatures for evidence) — never trust client `Content-Type` alone.
4. **PDF Integrity Check:** Open with PyMuPDF (`fitz`) to detect corrupt or password-protected PDFs before accepting (`ERR-003`, `ERR-004`).

## 2. Private Storage & Opaque Keys
- **Storage Key Format:** `companies/{company_id}/{category}/{uuid4}.{ext}` — **never** use original filenames as filesystem/bucket paths (prevents path traversal and collisions).
- **Checksum:** Compute `SHA-256` on upload and persist in `checksum_sha256`.
- **Access Control:** Files are never served via public static URLs. Downloads stream through `GET /api/v1/company/documents/{id}/download` after verifying `company_id` ownership and logging access metadata (user ID, document ID, timestamp — never file contents).

## 3. StorageAdapter Abstraction
- **Development (`LocalStorageAdapter`):** Stores files under `UPLOAD_DIR=./storage/uploads` (gitignored).
- **Production (`S3CompatibleStorageAdapter`):** Uses `boto3` against private S3/Cloudflare R2 bucket with bucket public access blocked.
- **Deletion:** Deleting a `Tender` or `CompanyDocument` removes DB metadata in a transaction and deletes the corresponding storage object.
