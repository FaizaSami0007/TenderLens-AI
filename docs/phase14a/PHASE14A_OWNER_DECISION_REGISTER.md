# Phase 14A — Owner Decision Register

**Date:** 2026-12-26 (Owner approval required before Phase 14B–14G execution)

1. **Preferred PostgreSQL Provider:** Neon (Recommended) vs. Supabase PostgreSQL vs. Prisma Postgres vs. AWS Aurora.
2. **Preferred Private Object Storage Provider:** Cloudflare R2 Private Bucket (Recommended for 20 MB PDFs + `$0` egress) vs. Vercel Blob Private Store vs. Amazon S3 vs. Supabase Storage.
3. **Final Vercel Service Names:** Confirm `frontend` and `backend` in root `vercel.json`.
4. **Public Route Design:** Confirm `/api/(.*)` -> `backend` and `/(.*)` -> `frontend`.
5. **Worker / Queue Infrastructure:** Confirm whether to use presigned direct uploads (avoiding extra worker infra) or cap uploads at `4` MB initially.
6. **Proposed Cloud Region:** Select Vercel/DB/Storage co-located region (e.g., `sin1` Singapore or `iad1` US-East / `fra1` Frankfurt for Pakistan latency).
7. **Cost & Plan Assumptions:** Approve Hobby pilot (`$0`) vs. Pro + Launch production budget (`~$40–$58/mo`).
