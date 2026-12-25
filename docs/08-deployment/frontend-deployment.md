# Frontend Deployment (`frontend/vercel.json`)

## Build & Hosting
- Build command: `npm ci && npm run build` (`tsc -b && vite build`)
- Output directory: `dist/`
- Build-time env: `VITE_API_BASE_URL=https://<backend-host>/api/v1` (no secrets embedded).
- `frontend/vercel.json` provides SPA rewrite fallback (`/(.*) -> /index.html`) and security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`).
