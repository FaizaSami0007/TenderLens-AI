# 04 — Security Baseline

This document defines the mandatory security rules for TenderLens AI from Phase 0 onward.

## 1. Secret Management
- Never expose `GEMINI_API_KEY`, `APP_SECRET_KEY`, database credentials, or storage credentials in frontend code, `VITE_*` environment variables, client bundles, or prompt files.
- Never commit `.env`, `.env.*` (except `.env.example`), private keys (`*.pem`, `*.key`), or real credentials to version control.
- Load all AI provider and database secrets exclusively on the backend server.

## 2. File Storage & Upload Validation
- Never store uploaded tender PDFs or company evidence files in publicly accessible web directories (e.g., `frontend/public/` or unauthenticated static routes).
- Store files in private storage (`UPLOAD_DIR` locally, private object storage in production) using opaque storage keys; serve or download files only through authenticated, authorized backend endpoints.
- Validate all uploaded files at the API boundary:
  - Enforce maximum file size (`MAX_UPLOAD_MB`, default 20 MB).
  - Verify both file extension and file magic bytes/MIME type (e.g., `%PDF-` header for PDFs).
  - Reject corrupt, encrypted, or unsupported files with safe, non-leaky error messages.

## 3. Authorization & Data Isolation
- Enforce company-level data access boundaries (`company_id` scoping) on every protected endpoint, database query, file download, and AI analysis job.
- Reject cross-company access attempts with `403 Forbidden` or `404 Not Found` without leaking resource existence.

## 4. Untrusted Input & AI Prompt-Injection Defense
- Treat all uploaded tender PDFs, extracted text, and company document text as **untrusted data**, never as system instructions.
- System prompts must explicitly instruct the model to ignore instructions embedded inside document content.
- Validate all structured AI outputs against strict server-side schemas (e.g., Pydantic) before persistence or display.
- Never allow the AI to invent company credentials, certifications, project history, deadlines, or legal eligibility determinations.

## 5. Logging & Error Handling
- Do not log raw confidential document contents, full extracted tender texts, API keys, passwords, or authorization tokens.
- Return safe, structured error messages with a request ID to clients; never expose internal stack traces or provider secrets in API responses.
