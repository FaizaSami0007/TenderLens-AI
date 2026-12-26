# Phase 12D Container Verification

## Docker Engine Availability
`docker` is **not installed** in the local Windows environment (`Get-Command docker` returned none).

## Verification Status
- **Local Docker build & container runtime:** **NOT EXECUTED** (requires Docker Engine).
- **CI Container Verification:** Added `docker-verify` job in `.github/workflows/ci.yml` targeting `ubuntu-latest`.

## Reproducible Commands for a Docker-Enabled Host
```bash
docker build -t tenderlens-backend:verify -f backend/Dockerfile backend
test "$(docker run --rm tenderlens-backend:verify id -u)" != "0"
! docker run --rm tenderlens-backend:verify test -f /app/.env
docker run -d --name tl-verify -p 10000:10000 -e PORT=10000 -e APP_ENV=production -e DEBUG=false \
  -e DATABASE_URL="postgresql+psycopg://USER:PASS@HOST:5432/DB" \
  -e JWT_SECRET_KEY="replace-with-32-char-random-secret-here" \
  -e FRONTEND_ORIGIN="https://staging.example.com" tenderlens-backend:verify
curl -i http://127.0.0.1:10000/api/v1/health
docker rm -f tl-verify
```
