# Vercel PDF Processing Validation

## 1. Official Vercel Platform Limits
- **Execution Duration:** Up to **300 seconds (5 minutes)** on Hobby with Fluid compute.
- **Python Bundle Limit:** **500 MB** uncompressed (5 GB with `VERCEL_SUPPORT_LARGE_FUNCTIONS=1`). Measured backend `app/` + `migrations/` + `.venv/Lib/site-packages/` = **135.05 MB**.
- **Request Body Limit:** **4.5 MB** (`4,718,592` bytes) per Serverless Function invocation.

## 2. Measured PyMuPDF Synthetic Benchmarks (`fitz.open(stream=raw, filetype="pdf")`)
| Synthetic PDF | Size (bytes) | Extraction Duration | Extracted Pages |
|---|---|---|---|
| 5 pages | 2,689 | 8.01 ms | 5 |
| 20 pages | 9,381 | 5.63 ms | 20 |
| 50 pages | 22,890 | 11.61 ms | 50 |

## 3. Conclusion
- Digital-text PDF extraction runs in-memory in milliseconds without local disk writes, fitting comfortably within Vercel's 300s duration limit.
- For PDFs > 4.5 MB (up to `MAX_UPLOAD_MB=20`), direct browser-to-B2 presigned `PUT` upload (`S3StorageAdapter.generate_presigned_upload_url`) is required to avoid `413 FUNCTION_PAYLOAD_TOO_LARGE`.
