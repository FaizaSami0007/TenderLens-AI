# ADR-008: File Storage — Single-Instance Persistent Private Disk (`D-008`)

- **Status:** Accepted (Single-Instance Persistent Private Disk)
- **Date:** 2026-12-25 (Owner Decision Recorded: 2026-12-26)

## 1. Problem
Store uploaded tender PDFs and company evidence documents privately outside public web roots, surviving ephemeral container restarts in production (Render).

## 2. Alternatives Considered
1. **Local filesystem only (`./storage/uploads`):** Works locally, loses files on Render free/ephemeral deploys.
2. **Database BLOB (`BYTEA`):** Bloats PostgreSQL backups and memory.
3. **`StorageAdapter` abstraction:** `LocalStorageAdapter` (dev) + `S3CompatibleStorageAdapter` (Cloudflare R2 / AWS S3 / Supabase Storage in prod) using opaque UUID `storage_key`s.

## 3. Approved Decision (`D-008`, 2026-12-26) & Consequences
Adopt **`LocalStorageAdapter` backed by a durable persistent private disk** (`UPLOAD_DIR` on the owner-managed backend server) for the initial release, while retaining the `StorageAdapter` abstraction for future S3/R2 migration.
- **Privacy & Security:** Uploads remain outside publicly served frontend directories (never on Vercel), use opaque UUID `storage_key`s, enforce PDF magic-byte/size validation and path-traversal checks, and stream only after backend `company_id` authorization.
- **Single-Instance & Backup Constraint:** Multi-instance horizontal scaling and shared distributed object storage are **out of scope** for the initial release. Both PostgreSQL and the persistent upload disk must be included in backup/recovery procedures (`D-010`).
