# Product Scope & MVP Definition

## 1. Scope Overview
TenderLens AI is an AI-powered **decision-support** platform for small and medium IT/software companies (initially targeting Pakistan, with procurement authority and jurisdiction recorded per tender). The MVP prioritizes a complete, verifiable end-to-end tender-review workflow over breadth of secondary features.

## 2. MoSCoW Scope Breakdown

### Must Have (MVP Core)
| Area | Scope Item | Justification |
|---|---|---|
| Auth & Isolation | User registration, login, logout, current-user identity (`/auth/me`), company-scoped authorization | Required to protect confidential tender and company evidence data (`BR-001`, Security Baseline). |
| Company & Evidence | Company profile, past projects, private evidence upload, metadata/expiry, `Uploaded → Extracted → Reviewed → Verified` lifecycle | Evidence matching cannot function without a structured, verified company evidence library. |
| Tender Workspace | Create tender workspace (authority, jurisdiction, category, deadline), search/filter tender library | Required to organize tenders and avoid conflating procurement regimes (e.g., Federal PPRA vs KPPRA). |
| Document Pipeline | Validated PDF upload, page-aware text extraction (with OCR fallback path for scanned pages) | Foundation for all downstream AI extraction and source citations. |
| AI Extraction & Review | Async analysis job status, structured extraction (eligibility, technical, financial, docs, deadlines, evaluation, scope) with page/section citations, human review/edit/confirm/reject | Core AI value proposition; human review prevents silent AI errors. |
| Matching & Compliance | Evidence matching (`Matched`, `Gap Identified`, `Needs Verification`), manual linking/override, compliance checklist with notes and internal completeness indicator | Distinguishes TenderLens AI from a generic PDF chatbot. |
| Reporting | Grounded Tender Analysis Report (summary, requirements, gaps, caveats, citations) | Delivers immediate decision-support output for bid/no-go review. |

### Should Have (Post-Core / Secondary MVP)
| Area | Scope Item | Justification |
|---|---|---|
| Auth | Password recovery / reset flow | Important for production usability, secondary to core workflow demonstration. |
| Evidence | Keyword/filter search across company evidence | Improves usability as evidence library grows. |
| AI Assistant | Source-grounded Tender Q&A with citations and explicit unanswered-question handling | High-value interactive feature, builds on extracted chunks. |
| Bid Preparation | Editable proposal draft grounded in verified company facts with missing-input placeholders | Accelerates bid writing once requirements and gaps are known. |
| Reporting | Downloadable report export (Markdown/HTML/PDF) | Convenient sharing outside the web app. |
| Deadlines | Deadline & milestone tracker with reminder preferences and overdue indicators | Improves operational tracking after tender intake. |

### Could Have (Optional / Stretch)
| Area | Scope Item | Justification |
|---|---|---|
| Comparison | Side-by-side comparison of multiple tenders (`FR-CMP-001`) | Useful for bid prioritization, but not required for single-tender analysis workflow. |

### Won't Have in Initial Release (Explicitly Excluded)
| Excluded Capability | Justification |
|---|---|
| Automated procurement-portal scraping (PPRA/EPADS/KPPRA) | Portal structures, CAPTCHAs, and terms of service create legal and maintenance risks; users supply PDFs directly. |
| Automated bid submission | High legal/financial liability; TenderLens AI is strictly a decision-support tool. |
| Legal eligibility guarantees or win-probability prediction | Misleading and legally inappropriate; system provides advisory evidence completeness only. |
| Automatic external verification of certificates with issuing authorities | Requires external government/third-party APIs outside project scope. |
| Full ERP, accounting, HR, or supplier-management suite | Outside core tender intelligence scope and exceeds student MVP capacity. |
| Multi-currency automated financial modeling or tax calculation | High risk of calculation errors; system preserves stated currencies and flags ambiguities. |

## 3. MVP End-to-End Critical Path
1. User registers/signs in and accesses their company workspace.
2. User creates/updates the company profile and uploads/verifies company evidence.
3. User creates a tender workspace (recording authority and jurisdiction) and uploads a tender PDF.
4. System validates the PDF, extracts page-aware text, and runs AI requirement extraction.
5. User reviews, edits, or confirms extracted requirements with source page references.
6. System matches requirements against company evidence (`Matched` / `Gap Identified` / `Needs Verification`).
7. User reviews compliance gaps and notes in the Compliance Center.
8. System generates a grounded Tender Analysis Report with explicit caveats.
