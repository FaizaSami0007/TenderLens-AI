# Phase 14C.0.4 — Vercel Hobby & Vercel Services Audit
**Classification:** **`VERIFIED — ZERO BILLING RISK`** *(non-commercial / academic only; `4.5 MB` body limit)*  
**Verification Date:** 2026-12-26

## 1. Official Evidence & `vercel.json` Compatibility
- **Tracked `vercel.json` Inspected:** Defines `services.backend` (`root: "backend"`, `framework: "fastapi"`, `entrypoint: "app/main.py"`), `services.frontend` (`root: "frontend"`, `framework: "vite"`, `outputDirectory: "dist"`), and `rewrites` (`/api/(.*)` -> `backend`, `/(.*)` -> `frontend`).
- **Vercel Services on Hobby (`https://vercel.com/docs/services`, `https://vercel.com/docs/limits`):** Vercel Services multi-service routing and Python/FastAPI functions are supported on the **Hobby** plan (`$0/mo`, no credit card required, no automatic Pro upgrade, no overage billing; fair-use exhaustion pauses/throttles rather than charging).
- **Resource Limits on Hobby:** `300s` max duration (Fluid Compute), fixed `2 GB RAM / 1 vCPU`, `100 GB` Fast Data Transfer, `10 GB` Fast Origin Transfer, `1M` CDN & Function requests, `4 CPU-hrs/mo`, `360 GB-hrs/mo`.
- **4.5 MB Request Body Limit:** Hard-capped at `4.5 MB` on Hobby (`20 MiB` beta opt-in requires Pro + Fluid Compute + `4 GB` memory). Therefore, `20 MB` PDFs **must** use direct-to-B2 presigned PUT uploads.
- **Commercial Restriction:** Hobby is strictly **non-commercial / personal / academic**. Commercialization requires **Vercel Pro (`$20/mo` per seat)**.
