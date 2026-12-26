# Phase 14B.3 — `.dockerignore` Remediation

**Date:** 2026-12-26

## Changes
1. **Root `.dockerignore`:** Replaced unanchored `storage` and `uploads` with `/storage`, `/uploads`, `/backend/storage`, `/backend/uploads`.
2. **Created `backend/.dockerignore`:** Because `docker build -t tenderlens-backend:ci -f backend/Dockerfile backend` uses `backend/` as the Docker build context, `backend/.dockerignore` explicitly excludes `.git`, `.venv`, `**/__pycache__`, `**/.pytest_cache`, `**/.ruff_cache`, `/storage`, `/uploads`, `.env`, `.env.*` (`!.env.example`, `!.env.production.example`), `*.zip`, and `tests`, while **including** `app/services/storage/`.
