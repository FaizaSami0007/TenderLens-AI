# Frontend Deployment (`frontend/vercel.json`)

## Build & Hosting
- Build command: `npm ci && npm run build` (`tsc -b && vite build`)
- Output directory: `dist/`
- Build-time env: `VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1` (no secrets embedded; see `frontend/.env.production.example`).
- `frontend/vercel.json` provides SPA rewrite fallback (`/(.*) -> /index.html`) and security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).

## Phase 12F Verification
- Clean install (`npm ci`: 322 packages), `npm audit` (0 vulnerabilities), `npm run lint`, `npm test` (9 files, 24 tests), and `npm run build` (`dist/` with 0 `.map` files and 0 secret strings) verified on 2026-12-26.
- See `phase12f-vercel-project-configuration.md`, `phase12f-frontend-security-audit.md`, `phase12f-api-connectivity-readiness.md`, `phase12f-preview-deployment-runbook.md`, and `phase12f-final-assessment.md`.
