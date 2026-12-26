# TenderLens AI — Security Posture and Pilot Limitations

## 1. Verified Security Controls
- **PostgreSQL 17 Isolation:** Bound strictly to `127.0.0.1:5432` and `[::1]:5432`; least-privilege `tenderlens_app` runtime role.
- **Explicit CORS Allowlist:** `FRONTEND_ORIGIN=https://tenderlens-ai-eight.vercel.app` with `allow_credentials=True`; unauthorized origins rejected (`400`/`403`).
- **Authentication & Refresh Rotation:** In-memory JWT access token (`60` min), `HttpOnly`, `Secure`, `SameSite=None` refresh cookie (`path=/api/v1/auth`), `User.token_version` rotation & replay rejection (`401`), `Origin` CSRF validation on `/auth/refresh`, and `/auth/logout` revocation.
- **Tenant Isolation:** All company, document, tender, compliance, Q&A, and proposal endpoints enforce `company_id` ownership (`403`/`404` on cross-tenant access).
- **Server-Side Secrets & Deterministic AI:** Zero backend secrets in Vite bundle; `GEMINI_API_KEY` disabled (deterministic-only); PDFs stored privately via `LocalStorageAdapter` (`./storage/uploads`) with `%PDF-` magic-byte and SHA-256 checks.

## 2. Operational Limitations (Academic Pilot Only)
- **Single-Machine Uptime:** Service stops when the owner's Windows laptop sleeps, shuts down, or loses internet.
- **Ephemeral Tunnel URL:** Quick Tunnel URLs change on every `cloudflared` restart.
- **Local Storage & Backups:** Documents and database reside on the laptop's local disk; not a highly available production SLA.
