# Phase 13B — Backend Origin & Tunnel Template Verification

**Phase:** 13B — PostgreSQL Network Exposure Remediation & Local Security Verification

## 1. FastAPI Origin (`127.0.0.1:8000`)
- **Observed Listener:** `127.0.0.1:8000` (`LISTENING`, PID `23252`).
- **Security Controls Verified:** `APP_ENV=production` validates strong `JWT_SECRET_KEY`, `DEBUG=false`, non-wildcard HTTPS `FRONTEND_ORIGIN`, `/docs` & `/redoc` disabled, standardized `error` envelopes, `X-Request-ID`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `company_id` tenant isolation.
- **Tunnel Template (`docs/08-deployment/cloudflared-config.example.yml`):** Routes only `api.<owner-domain>` to `http://127.0.0.1:8000` with `- service: http_status:404` catch-all and zero database/storage routes.
