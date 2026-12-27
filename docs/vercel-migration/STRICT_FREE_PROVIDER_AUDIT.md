# Strict Free Provider Audit (No-Credit-Card Policy)

**Verification Date:** 2026-12-27

| Provider | Feature | Free? | Card required? | Paid upgrade required? | Decision |
|---|---|---|---|---|---|
| **Vercel Hobby** | Vite frontend + FastAPI Python runtime (Vercel Services Beta) | Yes ($0/mo; 100 GB bandwidth, 10 GB origin transfer, 300s Fluid compute) | **No** | No (non-commercial personal/academic use; pauses at limit) | **APPROVED** |
| **Neon Free** | Managed PostgreSQL 17 (1 GB/project, 100 CU-hrs/mo, 5 GB egress, `-pooler` + direct URLs) | Yes ($0/mo permanent Free plan) | **No** | No (suspends at limit until next cycle; no overages) | **APPROVED** |
| **Backblaze B2 Free** | Private S3-compatible object storage (10 GB free, 3x egress, free standard APIs) | Yes ($0/mo up to 10 GB) | **No** (for free-tier signup) | No (do not add payment method; enforce app quota) | **APPROVED** |
| **Cloudflare R2** | Object storage (10 GB/mo free) | Yes | **Yes (card mandatory to enable R2)** | N/A | **REJECTED (Card Required)** |
| **Fly.io** | Compute + Postgres | $5/mo credit | **Yes (card mandatory)** | N/A | **REJECTED (Card Required)** |
| **Railway Hobby** | Always-on FastAPI | $5/mo minimum | **Yes (card mandatory for Hobby)** | Yes ($5/mo min) | **REJECTED (Paid/Card)** |
| **Render PG Free** | PostgreSQL | 30 days only | No | Yes (deleted after 30d) | **REJECTED (30d Expiry)** |

## Official References
- Vercel Hobby & Limits: https://vercel.com/docs/plans/hobby , https://vercel.com/docs/services
- Neon Plans: https://neon.com/pricing , https://neon.com/docs/introduction/plans
- Backblaze B2 Signup & S3 Docs: https://www.backblaze.com/sign-up/s3 , https://www.backblaze.com/docs
