# TenderLens AI — Academic Pilot Handover
**Date:** 2026-12-26  
**Repository:** `https://github.com/FaizaSami0007/TenderLens-AI` (`main`, commit `bad7163`)  
**Production Frontend URL:** `https://tenderlens-ai-eight.vercel.app` (Bundle `index-CP-jALni.js`, `336,475` bytes)  
**Active Architecture:** `Browser -> Vercel React Frontend -> Cloudflare Quick Tunnel -> Local FastAPI (127.0.0.1:8000) -> Local PostgreSQL 17 (127.0.0.1:5432) & LocalStorageAdapter`

## 1. Historical vs. Active Architecture
- **Active Academic Pilot Scope:** React/Vite frontend on Vercel (`Root Directory = frontend`), local Windows FastAPI (`127.0.0.1:8000`), local PostgreSQL 17 (`127.0.0.1:5432`, `tenderlens_app` least-privilege role), `LocalStorageAdapter` (`./storage/uploads`), Cloudflare Quick Tunnel (`https://<random>.trycloudflare.com`), and **deterministic-only AI** (`GEMINI_API_KEY` unset/disabled).
- **Superseded Historical Records (Preserved for Traceability):** Earlier docs in `README.md` (Render), `docs/phase14a`–`docs/phase14b` (Vercel multi-service), and `docs/phase14c0`–`docs/phase14c1b0` (Neon PostgreSQL, Cloudflare R2, Backblaze B2) are **not** part of the active academic pilot.

## 2. Verified Capabilities & Baseline
- **Automated Verification:** Backend Pytest `51 passed`, Ruff `0`, Frontend Vitest `36 passed`, ESLint `0`, TypeScript `0`, Vite Build `0`.
- **Verified Features:** Auth & refresh-token rotation, tenant isolation, Company Profile, Company Documents (PDF upload/extraction), Tender Library, Tender PDF upload/extraction, Compliance Center, Source-Grounded Q&A, Tender-scoped Proposal Drafting (`ProposalWorkspacePanel` + `.docx` export), updated Dashboard links, and Bid Workspace guidance.
- **Advisory Disclaimer:** TenderLens AI is a decision-support tool; it never guarantees legal eligibility, official compliance, or tender-winning probability.

## 3. Handover Package Index
- [WINDOWS_OPERATIONAL_RUNBOOK.md](./WINDOWS_OPERATIONAL_RUNBOOK.md)
- [ENVIRONMENT_CONFIGURATION_GUIDE.md](./ENVIRONMENT_CONFIGURATION_GUIDE.md)
- [OWNER_BROWSER_ACCEPTANCE_CHECKLIST.md](./OWNER_BROWSER_ACCEPTANCE_CHECKLIST.md)
- [SECURITY_AND_LIMITATIONS.md](./SECURITY_AND_LIMITATIONS.md)
- [ACADEMIC_DEMO_SCRIPT.md](./ACADEMIC_DEMO_SCRIPT.md)
- [TROUBLESHOOTING_GUIDE.md](./TROUBLESHOOTING_GUIDE.md)
