# ADR-008: File Storage — Abstracted Private Storage (Local Dev + S3-Compatible Production)

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
Store uploaded tender PDFs and company evidence documents privately outside public web roots, surviving ephemeral container restarts in production (Render).

## 2. Alternatives Considered
1. **Local filesystem only (`./storage/uploads`):** Works locally, loses files on Render free/ephemeral deploys.
2. **Database BLOB (`BYTEA`):** Bloats PostgreSQL backups and memory.
3. **`StorageAdapter` abstraction:** `LocalStorageAdapter` (dev) + `S3CompatibleStorageAdapter` (Cloudflare R2 / AWS S3 / Supabase Storage in prod) using opaque UUID `storage_key`s.

## 3. Recommendation & Consequences
Adopt **`StorageAdapter` abstraction**: `LocalStorageAdapter` (`UPLOAD_DIR=./storage/uploads`) in development, and **`S3CompatibleStorageAdapter`** (e.g., Cloudflare R2 or S3) in production.
- **Consequences:** Files are never stored under public static routes and never indexed by original filename. Downloads stream through authenticated backend endpoints after `company_id` authorization checks.
- **Human Approval:** Required at Milestone Gate `G3`.
