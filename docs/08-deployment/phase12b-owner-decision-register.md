# Phase 12B — Owner Decision Register

All decisions below remain **Proposed / Unresolved**. Deployment to staging or production is paused until the project owner records explicit approval.

---

## D-007 — AI Provider (`ADR-007`)
- **Option A: Gemini-Powered Launch**
  - Uses `gemini-2.5-flash` via `google-genai` behind server-side `AIProviderAdapter` / `AIAnswerProvider` with `GEMINI_API_KEY` stored only in platform environment variables.
  - Requires provider failure handling (`503`), rate/cost monitoring, and mandatory human review of AI outputs.
- **Option B: Deterministic-Only Launch (Recommended for Immediate Safe Staging)**
  - Retains PyMuPDF page extraction, PostgreSQL `tsvector` lexical retrieval, deterministic candidate matching, `BR-004` compliance review, and 13-section deterministic proposal drafting + `.docx` export.
  - AI extraction and generative Q&A remain explicitly labeled `provider_unavailable` (`503`), never faking AI output.
  - *Academic/Demo Implication:* Demonstrates full end-to-end architecture, security, and grounding without live LLM token costs or external API dependency.

## D-008 — Private Document Storage (`ADR-008`)
| Factor | Option A: Single Instance + Durable Persistent Disk | Option B: Private S3-Compatible Object Storage (R2 / S3) |
|---|---|---|
| Privacy & Access | Private filesystem; UUID keys; backend auth | Private bucket; no public URLs; server IAM / short-lived signed URLs |
| Tenant Isolation | Enforced via `company_id` DB ownership before read | Enforced via `company_id` DB ownership + prefixed/UUID keys |
| Durability & Backup | Depends on host volume snapshots | High durability + bucket versioning |
| Multi-Instance | **Not supported** (single instance only) | **Fully supported** |
| Complexity / Cost | Low complexity; low disk cost | Medium complexity (`StorageAdapter` S3 impl); object storage fees |
| Migration Effort | Zero code change (`LocalStorageAdapter`) | Requires implementing S3 `StorageAdapter` & migrating any local files |

## D-009 — Hosting and Database Providers
- **Frontend Host:** Vercel (or equivalent static/SPA host supporting `frontend/vercel.json` rewrites).
- **Backend Host:** Render (or equivalent Docker/ASGI host running `backend/Dockerfile`).
- **Managed Database:** Managed PostgreSQL 17 with SSL (`?sslmode=require`) and connection limits sized for FastAPI/SQLAlchemy.
- **Private Storage:** Persistent disk (Option A) or Cloudflare R2 / AWS S3 (Option B).
- *Status:* No provider accounts, subscriptions, buckets, or DNS records have been created.

## D-010 — Backup and Recovery Policy (Proposed Targets)
- **RPO:** `24 hours` (daily automated PostgreSQL snapshots + pre-migration manual snapshot).
- **RTO:** `2 hours` (restore into verified instance + redeploy container).
- **Retention:** `30 days` encrypted backup retention.
- *Status:* Proposed targets only; requires owner confirmation of hosting tier support and cost.
