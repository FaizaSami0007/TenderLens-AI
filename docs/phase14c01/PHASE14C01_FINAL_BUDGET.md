# Phase 14C.0.1 — Final Budget Scenarios

**Date:** 2026-12-26  
**Recommended Starting Commercial Production Budget:** **`~$31–$47/mo`** (`~$372–$564/yr`) (`PENDING OWNER APPROVAL`)

| Line Item | Dev / Pilot (Non-Prod) | Small Production (Recommended Start) | Growing SME (Scale) |
|---|---|---|---|
| **Vercel Hosting & Functions** | `$0/mo` (Hobby) | `$20/mo` (Pro: 1 seat) | `$20–$40/mo` (Pro + team/usage) |
| **Neon PostgreSQL 17** | `$0/mo` (Free: 1 GB, 100 CU-hrs) | `~$10–$25/mo` (Launch: `$0.106/CU-hr`, `$0.35/GB-mo`) | `~$35–$80/mo` (Scale: `$0.222/CU-hr`, 30d PITR) |
| **Cloudflare R2 Storage & Ops** | `$0/mo` (`<= 10 GB` free) | `$0–$1/mo` (`<= 10 GB` free, `$0` egress) | `~$1–$5/mo` (`50–250 GB`, `$0` egress) |
| **Independent Encrypted DB Backups (in R2)** | `$0/mo` | `$0/mo` (within R2 10 GB free tier) | `~$0.50–$1/mo` |
| **Domain & Basic Monitoring** | `~$1/mo` (`~$12/yr`) | `~$1/mo` (`~$12/yr`, Vercel/Neon built-in logs) | `~$1–$5/mo` |
| **Estimated Monthly Total** | **`~$0–$1/mo`** | **`~$31–$47/mo`** | **`~$57.50–$131/mo`** |
| **Estimated Annual Total** | **`~$0–$12/yr`** | **`~$372–$564/yr`** | **`~$690–$1,572/yr`** |

**Overage Risks:** Sustained heavy Neon compute without idle scale-to-zero (Launch `$0.106/CU-hr`) or exceeding Vercel Pro included bandwidth/function duration.
