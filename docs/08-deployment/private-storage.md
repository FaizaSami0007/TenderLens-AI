# Private Document Storage (`ADR-008`)

## Current Implementation & Limitations
- Uses `LocalStorageAdapter` (`UPLOAD_DIR`), enforcing server-generated UUID storage keys, PDF magic-byte validation, max size (`MAX_UPLOAD_MB`), path traversal checks, and tenant ownership before access.
- Generated `.docx` proposals are streamed directly in memory (`build_proposal_docx`) without writing public static files.
- **Limitation:** Ephemeral container filesystems are NOT durable across redeploys or multi-instance scaling. Single-instance persistent disk is required unless an S3/R2 object-storage backend (`ADR-008`) is approved and implemented.
