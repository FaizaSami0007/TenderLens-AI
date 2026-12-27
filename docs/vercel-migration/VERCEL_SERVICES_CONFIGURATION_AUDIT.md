# Vercel Services Configuration Audit

## 1. Current Root `vercel.json` vs Official Vercel Services Schema
- **Vercel Services Status:** Beta (Python/FastAPI runtime is GA and supported on Hobby).
- **Frontend Service:** `root: "frontend"`, `framework: "vite"`, `installCommand: "npm ci"`, `buildCommand: "npm run build"`, `outputDirectory: "dist"`.
- **Backend Service:** `root: "backend"`, `framework: "fastapi"`, `entrypoint: "app/main.py"`.
- **Rewrite Order:** `/api/(.*)` -> `backend` BEFORE `/(.*)` -> `frontend`.

## 2. Routing & Prefix Preservation
Official Vercel Services rewrites preserve the original request path (no prefix stripping):
| Public Request | Matched Rewrite | Path Received by FastAPI |
|---|---|---|
| `/api/v1/health` | `/api/(.*)` -> `backend` | `/api/v1/health` |
| `/api/v1/auth/login` | `/api/(.*)` -> `backend` | `/api/v1/auth/login` |
| `/api/v1/auth/register` | `/api/(.*)` -> `backend` | `/api/v1/auth/register` |
| `/api/v1/tenders` | `/api/(.*)` -> `backend` | `/api/v1/tenders` |
| `/api/v1/company/documents` | `/api/(.*)` -> `backend` | `/api/v1/company/documents` |
| `/login`, `/dashboard` | `/(.*)` -> `frontend` | Served by Vite SPA |

## 3. Required Dashboard Correction & Remaining Limitations
- **Dashboard Action Required:** Clear `Root Directory` from `frontend` to repository root in Vercel Project Settings so root `vercel.json` Services is used.
- **4.5 MB Payload Limit:** Direct uploads through `/api/v1` are capped at 4.5 MB; PDFs > 4.5 MB require presigned `PUT` direct-to-B2 upload (`S3StorageAdapter.generate_presigned_upload_url`).
- **Vercel CLI:** Not installed locally (`vercel-cli-not-installed`), so remote `vercel build` was not executed locally.
