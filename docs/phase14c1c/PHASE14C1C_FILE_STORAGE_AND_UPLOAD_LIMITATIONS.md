# Phase 14C.1C — File Storage and Upload Limitations

- **Local Storage (`LocalStorageAdapter`):** All PDFs remain on the laptop's local private disk (`./storage/uploads`) with UUID keys, `%PDF-` magic-byte checks, and SHA-256 integrity validation.
- **Upload Limit Comparison:**
  - **Through Vercel External Rewrite:** Standard Vercel routing/Hobby caps request bodies at **`4.5 MB`** (uploads `> 4.5 MB` risk `413 Payload Too Large`), and external rewrites have a `120s` timeout.
  - **Direct Tunnel (`VITE_API_BASE_URL=https://<tunnel>.trycloudflare.com/api/v1`):** Cloudflare Quick Tunnel allows up to **`100 MB`**, so TenderLens AI's full **`20 MB` PDF** limit (`MAX_UPLOAD_MB = 20`) works end-to-end without cloud object storage.
- **Downloads:** Authenticated tenant-checked endpoints stream files directly from local disk over the HTTPS tunnel.
- **Backups:** Local `pg_dump -Fc` and `./storage/uploads` copies on `D:` (`102.35 GB` free) remain the pilot backup mechanism.
