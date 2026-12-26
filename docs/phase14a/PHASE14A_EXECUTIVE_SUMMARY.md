# Phase 14A — Executive Summary

**Phase:** 14A — Vercel Multi-Service Architecture, Cloud Database & Private Object Storage Planning  
**Date:** 2026-12-26  
**Overall Verdict:** **PASS WITH ISSUES**

## Summary
TenderLens AI can safely operate on **Vercel Services** (`frontend` Vite + `backend` FastAPI in one Vercel project) backed by **cloud-managed PostgreSQL 17** and **private cloud object storage**, provided three engineering adaptations are completed in Phases 14B–14D:
1. **Database Connection Pooling (`session.py`):** Replace `pool_size=5, max_overflow=10` with serverless-safe `NullPool` (plus a provider-managed transaction pooler for runtime) and a separate direct URL for Alembic migrations.
2. **4.5 MB Vercel Function Payload Limit:** Vercel Functions enforce a strict **4.5 MB** request/response body cap (`413` above 4.5 MB), whereas `MAX_UPLOAD_MB` is `20` MB. Uploads/downloads > 4.5 MB must use authorized two-step presigned URLs (or client upload tokens) to private object storage rather than streaming raw bytes through FastAPI.
3. **Private Object Storage Adapter (`storage/`):** Add a cloud `StorageAdapter` (recommended: **Cloudflare R2** private bucket or **Vercel Blob** private store) while preserving `LocalStorageAdapter` for local dev and migration.

No external resources were created, connected, or deployed in Phase 14A.
