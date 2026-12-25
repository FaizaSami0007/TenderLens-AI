# Security Architecture

*(Extends Phase 0 [security-baseline.md](security-baseline.md) — no formal security certification is claimed.)*

- **Authentication & Passwords:** `Argon2id` password hashing; JWT access tokens (`60 min`) + `HttpOnly; Secure; SameSite=None` refresh cookies; `token_version` revocation on logout.
- **Authorization & Isolation:** Mandatory `get_current_user` dependency injecting `company_id` into every repository query (`BR-001`).
- **CSRF & XSS:** `Authorization: Bearer` header eliminates CSRF on API mutations; React JSX auto-escaping + strict Content-Security-Policy (CSP) + `HttpOnly` refresh cookie mitigate XSS token theft.
- **SQL Injection Prevention:** Exclusively parameterized SQLAlchemy 2.x ORM queries; zero raw string-interpolated SQL.
- **File Upload & Private Storage:** Extension + `%PDF-` magic-byte check + `20 MB` cap + PyMuPDF integrity check + opaque UUID storage keys + authenticated download streaming.
- **API Key & Secret Management:** `GEMINI_API_KEY` and `APP_SECRET_KEY` live strictly in backend environment variables (`.env` locally, Render secret env vars in prod), never in `VITE_*` or VCS.
- **Rate Limiting:** Per-IP / per-user rate limits on `/auth/login`, `/auth/register`, `/tenders/{id}/analyze`, and `/tenders/{id}/questions`.
- **Logging & Retention:** Structured JSON logs with `request_id`; redaction of passwords, tokens, API keys, and raw PDF text (`NFR-PRV-002`). Users can delete tenders/documents at any time (`NFR-PRV-001`).
- **Third-Party AI Data Handling:** Disclosed in `Help / Privacy Notice` (`SCR-20`): only necessary tender text is sent server-side to Google Gemini API.
