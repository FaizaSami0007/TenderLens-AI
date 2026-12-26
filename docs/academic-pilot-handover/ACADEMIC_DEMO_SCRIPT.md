# TenderLens AI — 8–12 Minute Academic Demonstration Script

Use **synthetic** company and tender data only. Never claim legal eligibility guarantees, official compliance certification, or tender-winning probability.

1. **Problem & Solution (1 min):** Introduce how SME IT companies struggle to parse multi-page procurement PDFs, match company evidence, and draft compliant proposals; introduce TenderLens AI as an advisory decision-support platform.
2. **Sign In & Dashboard (1 min):** Open `https://tenderlens-ai-eight.vercel.app/login`, sign in as Demo Admin, show workspace isolation (`Demo Tech Solutions (Pvt) Ltd`), role badge, advisory disclaimer, and quick-workflow cards.
3. **Company Profile & Evidence (1.5 min):** Open `/company/profile` and `/company/documents` to show reusable company credentials and extracted PDF pages.
4. **Tender Upload & PDF Extraction (2 min):** Open `/tenders/upload` (or an existing synthetic tender), upload a synthetic tender PDF, and show deterministic PyMuPDF page extraction and source traceability.
5. **Requirement Review & Compliance Matching (2 min):** Show extracted requirements, classification, candidate evidence matching, and human compliance review in `/compliance` / Tender Detail.
6. **Source-Grounded Q&A (1.5 min):** Ask a question in the Tender Assistant panel and highlight page-level source citations and honest uncertainty when evidence is missing.
7. **Proposal Drafting & DOCX Export (1.5 min):** Open the `Proposal` tab inside the tender (`/tenders/:id`), edit/review a section, show the Compliance Response Matrix, and export the `.docx` bid draft.
8. **Architecture & Security Close (1 min):** Summarize the zero-billing-risk pilot topology (Vercel SPA -> Cloudflare Quick Tunnel -> local FastAPI -> localhost-only PG 17, HttpOnly refresh rotation, and tenant isolation).
