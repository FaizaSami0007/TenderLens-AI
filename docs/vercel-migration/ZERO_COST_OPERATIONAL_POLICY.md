# Zero-Cost Operational Policy

1. **No Credit Card / Payment Method:** Never enter credit/debit card details on Vercel, Neon, or Backblaze B2.
2. **No Paid Trials or Automatic Upgrades:** Remain strictly on Vercel Hobby, Neon Free, and Backblaze B2 Free. Do not activate Vercel Pro, Neon Launch/Scale, or paid B2 features.
3. **Application-Level Storage Quota (`MAX_TOTAL_STORAGE_MB=9000`):** Backend rejects uploads with HTTP `413 STORAGE_QUOTA_EXCEEDED` before total stored PDFs reach Backblaze B2's 10 GB free ceiling.
4. **Database & Compute Hygiene:** Use `NullPool` on Vercel (`VERCEL=1`), avoid polling loops, and monitor Neon's 1 GB storage / 100 CU-hours / 5 GB egress limits.
5. **Hard Stop Rule:** If any quota approaches exhaustion, pause uploads/usage and delete unused test documents rather than adding a payment method.
