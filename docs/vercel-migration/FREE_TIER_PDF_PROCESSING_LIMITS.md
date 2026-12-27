# Free-Tier PDF Processing Limits

## 1. Measured Synthetic PDF Benchmarks (`extract_pdf_pages`)
| Workload | Size (bytes) | Pages | Extracted | OCR Needed | Duration |
|---|---|---|---|---|---|
| Text-heavy tender | 10,036 | 15 | 15 | 0 | 22.66 ms |
| Tables & grids | 40,712 | 10 | 10 | 0 | 7.26 ms |
| Scanned / image-only | 1,914 | 5 | 0 | 5 | 2.01 ms |
| Large 100-page tender | 57,841 | 100 | 100 | 0 | 71.39 ms |

## 2. Practical Limits & Constraints
- **OCR Not Implemented:** Scanned/image-only PDFs are flagged (`ocr_required_page_count`) rather than OCR-processed.
- **Upload Size:** Direct upload supports up to `MAX_UPLOAD_MB=20` MB; files > 4 MB automatically bypass Vercel's 4.5 MB Function request-body limit via presigned `PUT`.
- **Execution Duration:** Digital-text PDFs up to 100+ pages extract in < 100 ms in memory, well within Vercel Hobby's 300s Fluid compute limit.
