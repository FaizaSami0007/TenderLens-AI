# Phase 14B.3 — `.gitignore` Remediation

**Date:** 2026-12-26

## Change (`/.gitignore`)
Replaced unanchored `uploads/` and `storage/` with anchored runtime paths:
```gitignore
/uploads/
/storage/
/backend/uploads/
/backend/storage/
```

## Verification
- `git check-ignore -v backend/app/services/storage` -> exit `1` (**not ignored**)
- `git check-ignore -v backend/app/services/storage/__init__.py` -> exit `1` (**not ignored**)
- `git check-ignore -v backend/storage/uploads` -> `.gitignore:27:/backend/storage/	backend/storage/uploads` (exit `0` — **runtime data still ignored**)
- `backend/.env` remains ignored (`!! backend/.env`).
