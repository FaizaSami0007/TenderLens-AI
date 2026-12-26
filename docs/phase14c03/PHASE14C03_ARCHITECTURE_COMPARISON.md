# Phase 14C.0.3 — Three-Option Architecture Comparison

| Criterion | Option A — Zero-Billing-Risk Cloud Pilot | Option B — Self-Hosted Academic Pilot | Option C — Hybrid Pilot |
|---|---|---|---|
| **Stack** | **Vercel Hobby** + **Neon Free** + **Backblaze B2 Free** | Local Windows **PG 17** + **FastAPI** + **Vite** + **Local Disk** | **Vercel Hobby** + **Neon Free** + **Supabase Free Storage** |
| **Monthly Exposure** | **`$0/month`** | **`$0/month`** | **`$0/month`** |
| **Card Required** | **None** | **None** | **None** |
| **Auto-Billing Risk** | **Impossible** | **Impossible** | **Impossible** |
| **24/7 Remote Demo** | **Yes** (accessible from any evaluator browser) | **No** (offline when PC sleeps/shuts down) | **Yes** (but Supabase pauses after 7d idle) |
| **20 MB PDF Support** | **Yes** (presigned direct PUT to B2) | **Yes** (local FastAPI upload) | **Yes** (presigned PUT to Supabase `50 MB` cap) |
| **Storage Allowance** | **10 GB** (B2 Free, native versioning) | **102.35 GB** free on `D:` | **1 GB** (Supabase Free) |
| **D-010 Backups** | Encrypted `pg_dump -Fc` to B2 (`30d` lifecycle); `6h` native PITR | Encrypted `pg_dump -Fc` on `D:` (`30d` retention) | Same `6h` Neon PITR limitation + `1 GB` storage cap |
| **Commercial Suitability** | Requires Vercel Pro + Neon Launch + B2 Pay-As-You-Go | Not suitable for SaaS production | Requires Pro upgrades |

## Recommendation
**Primary Recommendation:** **Option A (Vercel Hobby + Neon Free + Backblaze B2 Free Tier)** for 24/7 remote academic demonstration with zero billing risk and `10 GB` private versioned object storage.  
**Offline Fallback:** **Option B (Self-Hosted Local)** when demonstrating in person without internet or external service dependencies.
