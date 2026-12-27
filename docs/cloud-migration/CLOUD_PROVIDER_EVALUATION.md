# TenderLens AI — Cloud Provider Evaluation

**Status:** Evaluation complete; **Owner Approval Pending** before account creation or provisioning.

## 1. Provider Comparison Table

| Category | Provider | Free / Trial Limitations | Estimated Monthly Cost | Advantages | Risks |
|---|---|---|---|---|---|
| **Backend Hosting** | **Render Web Services** | Free: 750 hrs/mo, 512 MB RAM, 0.1 CPU; spins down after 15 min inactivity (~50–60s cold start). | **$0/mo (Free)** or **$7/mo (Starter always-on)** | Native `render.yaml` + `Dockerfile`, TLS, `/api/v1/health/live` support, zero card needed for Free. | Free tier has 50–60s cold start after 15 min idle. |
| **Backend Hosting** | Railway | Free trial: $5 one-time credit (30 days); Free plan sleeps after 5–10 min idle; Hobby $5/mo minimum spend + usage. | **$5+/mo (Hobby)** | Fast builds, usage-based scaling. | Requires credit card for always-on Hobby; usage overages possible. |
| **Backend Hosting** | Fly.io | Free allowance: $5/mo credit, max 3 Machines, **credit card required**. | **$0–$5+/mo** | Edge regions, private networking. | Credit card mandatory; egress billed per GB. |
| **Managed PostgreSQL** | **Neon (Free / Launch)** | Free: **1 GB/project**, **100 CU-hrs/mo**, 5 GB egress, **6-hr restore history**, scales to zero after 5 min idle. No card required. | **$0/mo (Free)** or usage-based **Launch** ($0.106/CU-hr, $0.35/GB-mo) | True **PostgreSQL 17**, built-in `-pooler` + direct endpoints, no overages on Free, zero card. | 6-hr PITR on Free (use `pg_dump` for 30-day retention). |
| **Managed PostgreSQL** | Supabase | Free: 500 MB DB, **pauses after 1 week inactivity**, no automated backups on Free. | **$0/mo (Free)** or **$25/mo (Pro)** | PG 17, built-in extensions. | 500 MB cap; 1-week inactivity pause requires manual dashboard restore. |
| **Managed PostgreSQL** | Render PostgreSQL | Free: 1 GB, **expires & deleted after 30 days** (+14d grace). | **$0 (30d only)** or **$6+/mo** | Same platform as Render API. | **Unsuitable on Free** due to 30-day hard expiration. |
| **Object Storage** | **Backblaze B2** | Free: **10 GB storage**, free standard API calls, free egress up to 3x stored data. **No credit card required.** | **$0/mo (Free)**; $6.95/TB/mo beyond 10 GB | S3-compatible API (`boto3`), private buckets, no card required for free tier. | Egress >3x storage costs $0.01/GB. |
| **Object Storage** | Cloudflare R2 | Free: 10 GB/mo, 1M Class A, 10M Class B, zero egress. **Credit card required** to enable. | **$0/mo** (with card on file) | Zero egress fees, S3-compatible. | Credit card mandatory even for free tier. |

## 2. Recommendations
1. **Lowest-Cost Practical Option ($0/month, no credit card):** Vercel Hobby (Frontend) + Render Free Web Service (FastAPI) + Neon Free (PostgreSQL 17) + Backblaze B2 Free (Private S3 Storage).
2. **Best Reliability Option (~$7–$15/month):** Vercel Hobby + Render Starter ($7/mo always-on, no cold starts) + Neon Free/Launch + Backblaze B2 Free.
3. **Recommended Combination:** Start with **Render Free** (or **Render Starter $7/mo** if zero cold-start is desired for live demos) + **Neon Free (PostgreSQL 17)** + **Backblaze B2 Free (Private Bucket)** + **Vercel Hobby (Frontend)**.
