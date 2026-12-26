# Phase 12D CI Container Build (`.github/workflows/ci.yml`)

## Added `docker-verify` Job
- Runs on `ubuntu-latest` (Docker preinstalled).
- Builds `backend/Dockerfile` without pushing to any registry or triggering deployment.
- Verifies non-root runtime user (`id -u != 0`) and absence of `/app/.env` in image layers.
- Boots container with `PORT=10000`, `APP_ENV=production`, `DEBUG=false`, and verifies `/api/v1/health` responds (`200` or `503` degraded DB without crashing or running migrations).
- Also enforces `npm audit --omit=dev && npm audit` in `frontend-ci`.
