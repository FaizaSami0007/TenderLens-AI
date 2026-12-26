# Phase 14C.0.4 — Final Architecture Comparison

| Dimension | Option A — Cloud Pilot (`Vercel Hobby + Neon Free + B2 Free`) | Option B — Self-Hosted (`Windows PG17 + FastAPI + Vite + Disk`) | Option C — Hybrid (`Vercel Hobby + Neon Free + Supabase Free Storage`) |
|---|---|---|---|
| **Payment card** | Not required (private B2 bucket) | Not required | Not required |
| **Billing exposure** | None (hard-capped) | None | None |
| **Automatic upgrades** | No | No | No |
| **Overages** | Hard-capped (`403` / suspend / pause) | N/A | Hard-capped (`402` / suspend) |
| **PostgreSQL** | Neon Free PG 17 (`1 GB`, `100 CU-hrs`) | Local PG 17 (`102.35 GB` on `D:`) | Neon Free PG 17 |
| **FastAPI & Frontend** | Vercel Hobby (`4.5 MB` body cap, `4 CPU-hrs/mo`) | Local `uvicorn` + Vite (unlimited local) | Vercel Hobby |
| **Private documents** | B2 Free (`10 GB`, native versioning) | Local disk (`./storage/uploads`) | Supabase Storage (`1 GB`, pauses after 7d idle) |
| **20 MB uploads** | Supported (presigned PUT to B2) | Supported (native) | Supported (presigned PUT, `50 MB` cap) |
| **D-010** | Not natively met (`6h` PITR; pilot posture) | Pilot-ready locally (single-disk risk) | Not natively met (`6h` PITR) |
| **Availability** | 24/7 cloud (subject to cold starts/caps) | Only when PC is awake/online | 24/7 cloud (Supabase pauses after 7d idle) |
| **Academic demo** | **Best for remote evaluation** | **Best for in-person / offline demo** | Viable, smaller `1 GB` storage |
| **Commercial prod** | Requires Vercel Pro + Neon Launch + B2 paid | Not suitable | Requires Pro upgrades |

**Safest Cloud Recommendation:** **Option A (`Vercel Hobby + Neon Free + Backblaze B2 Free`)** for remote academic demonstration, with **Option B (Self-Hosted Local)** retained as the zero-dependency in-person fallback.
