# Phase 14A — Estimated Monthly Operating Cost Model

**Date:** 2026-12-26  
**Stack Assumed:** Vercel (`frontend` + `backend` Services) + Neon (PostgreSQL 17) + Cloudflare R2 (Private Object Storage)

| Cost Category | Low / Pilot (Free Tiers) | Moderate (Small SME Team) | Higher Usage |
|---|---|---|---|
| **Vercel Hosting & Functions** | `$0` (Hobby — non-commercial/eval only) | `$20/mo` (Pro seat) | `$20/mo` + usage overages |
| **PostgreSQL (Neon)** | `$0` (Free: 0.5 GB, 6h PITR) | `~$19–$35/mo` (Launch/Scale + PITR `$0.20/GB-mo`) | `~$69+/mo` (higher CU-hrs/storage) |
| **Object Storage (Cloudflare R2)** | `$0` (10 GB free/mo, `$0` egress) | `~$0–$2/mo` (`$0.015/GB-mo`, `$0` egress) | `~$5–$15/mo` |
| **Custom Domain** | `~$10–$15/yr` (~`$1/mo`) | `~$1/mo` | `~$1/mo` |
| **Total Estimated Monthly** | **`~$0–$1/mo`** (non-prod/pilot) | **`~$40–$58/mo`** | **`~$95–$110+/mo`** |

*Note: Verified tier rates from official Vercel, Neon, and Cloudflare R2 pricing pages (2026-12-26); actual usage-based overages depend on PDF volume and traffic.*
