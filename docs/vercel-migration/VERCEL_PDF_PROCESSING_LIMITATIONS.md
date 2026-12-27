# TenderLens AI — Vercel PDF Processing Limitations

- **Request Body Limit:** Vercel Functions enforce a **4.5 MB** (`4,718,592` bytes) request payload limit (`413 FUNCTION_PAYLOAD_TOO_LARGE`). PDFs ≤ 4.5 MB work directly via `/api/v1`; PDFs > 4.5 MB (up to `MAX_UPLOAD_MB=20`) require direct-to-storage presigned `PUT` uploads (`S3StorageAdapter.generate_presigned_upload_url`).
- **Execution Duration:** Fluid compute allows up to **300 seconds (5 minutes)** on Hobby, sufficient for synchronous PyMuPDF text extraction on standard tender PDFs.
- **Bundle Size:** Standard Python limit is **500 MB** uncompressed; `backend/.vercelignore` excludes `.venv/`, `tests/`, and `storage/`.
- **Ephemeral Filesystem:** Vercel `/tmp` is ephemeral; all persistent PDFs must use `S3StorageAdapter` (`STORAGE_BACKEND=s3`).
