# ADR-002: Authentication — JWT Bearer Tokens vs HTTP-Only Cookie Sessions

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
Choose a secure authentication mechanism between the React SPA (Vercel) and FastAPI backend (Render) supporting login, logout, `/auth/me`, role-based access, and cross-origin deployment.

## 2. Alternatives Considered
1. **HTTP-Only `SameSite` Cookie Sessions (Server/Signed Session):** Browser automatically sends cookie; immune to XSS token theft, but cross-origin (`vercel.app` → `onrender.com`) requires `SameSite=None; Secure` and explicit CSRF token protection.
2. **Stateless JWT Access Token (in memory) + HTTP-Only Refresh Cookie (or short-lived JWT Bearer):** Standard SPA pattern, immune to CSRF when sent in `Authorization: Bearer` header, but requires careful XSS hygiene and token revocation/logout handling.

## 3. Recommendation & Consequences
Recommend **HTTP-Only, Secure Cookie-based Session (or signed JWT stored in an `HttpOnly; Secure; SameSite=Lax/None` cookie) with CSRF double-submit header protection** — OR **short-lived JWT Bearer in memory + `HttpOnly` refresh cookie** if cross-origin third-party cookie blocking in Safari/Chrome is a risk on separate domains (`vercel.app` vs `onrender.com`).
- **Decision:** Use **JWT Bearer (`Authorization: Bearer <token>`, 60-minute expiry) held in memory (or `sessionStorage` with strict XSS CSP) + `HttpOnly; Secure; SameSite=None` refresh cookie (7 days)** with a server-side `token_version` / revocation check on logout (`FR-AUTH-003`).
- **Why:** Works reliably across separate Vercel + Render domains without third-party cookie blocking on API calls, prevents CSRF on `Authorization` header requests, and supports clean logout revocation.
- **Human Approval:** Required at Milestone Gate `G3`.
