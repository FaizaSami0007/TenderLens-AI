# Phase 14C.0 — Cost Analysis & Usage Scenarios

**Date:** 2026-12-26  
**Disclaimer:** Estimates based on verified public pricing as of 2026-12-26; actual invoices depend on real compute hours, storage growth, and traffic.

| Component | Dev / Pilot (Non-Prod Free Tiers) | Small Production (SME Launch) | Growing SME (Scale / D-010 30d PITR) |
|---|---|---|---|
| **Vercel Hosting & Functions** | `$0/mo` (Hobby — non-commercial eval only) | `$20/mo` (Pro: 1 seat, commercial use) | `$20–$40/mo` (Pro + team/usage) |
| **Cloud PostgreSQL (Neon)** | `$0/mo` (Free: `1 GB`, `100` CU-hrs, 6h PITR) | `~$10–$25/mo` (Launch: `$0.106/CU-hr`, `$0.35/GB-mo`, 7d PITR) | `~$35–$80/mo` (Scale: `$0.222/CU-hr`, 30d PITR, SOC 2) |
| **Private Object Storage (R2)** | `$0/mo` (`<= 10 GB`, `<= 1M` Class A, `$0` egress) | `$0–$1/mo` (mostly within 10 GB free tier; `$0` egress) | `~$1–$5/mo` (`50–250 GB`, `$0` egress) |
| **Estimated Total** | **`~$0/mo`** | **`~$30–$46/mo`** | **`~$56–$125/mo`** |

*Note: Selecting **Supabase Pro (`$25/mo`)** instead of Neon Launch adds predictable flat DB billing (`7d` daily backups included), but true minute-level PITR on Supabase requires an additional `~$100+/mo` add-on.*
