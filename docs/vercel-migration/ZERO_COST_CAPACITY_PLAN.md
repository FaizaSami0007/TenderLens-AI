# Zero-Cost Capacity Plan

## Explicit Assumptions
- Average tender PDF: **2.5 MB** (20–40 pages).
- Average company evidence PDF: **1.0 MB**.
- Extracted text + requirements + proposal rows per tender: **~150 KB** in PostgreSQL.

## Scenario Comparison

| Metric | Scenario 1: Small Academic Demo | Scenario 2: Regular Student Project | Scenario 3: Larger Multi-Company Pilot |
|---|---|---|---|
| Active Companies / Tenders | 2 companies, 5 tenders | 5 companies, 25 tenders | 15 companies, 150 tenders |
| PDFs Stored (B2 Free: 10 GB) | ~20 MB (Sufficient) | ~100 MB (Sufficient) | ~600 MB (Sufficient) |
| PostgreSQL Size (Neon Free: 1 GB) | ~5 MB (Sufficient) | ~25 MB (Sufficient) | ~120 MB (Sufficient) |
| Monthly Egress (Neon/Vercel: 5 GB / 100 GB) | < 0.2 GB (Sufficient) | ~0.5–1.5 GB (Sufficient) | ~3–6 GB (**Neon 5 GB egress may be reached first**) |
| Compute (Neon 100 CU-hrs/mo) | < 10 CU-hrs (Sufficient) | ~20–40 CU-hrs (Sufficient) | ~80–120 CU-hrs (**May hit 100 CU-hrs limit**) |
| **Free-Tier Verdict** | **Fully Supported ($0)** | **Fully Supported ($0)** | **Borderline — Neon 100 CU-hrs / 5 GB egress limit** |
