# TenderLens AI
**AI-Powered Tender Intelligence & Bid Preparation Platform**

TenderLens AI is a decision-support application concept for small and medium IT/software companies. It helps users understand uploaded tender documents, extract requirements, compare those requirements with company evidence, identify compliance gaps, and prepare bid documents.

> This repository is the project planning and development starter baseline. It is not a completed or deployed application.

## Project boundaries
- Initial domain: IT/software development tenders.
- Initial geography: Pakistan, with procurement authority/jurisdiction recorded per tender.
- The system analyzes documents supplied by the user; automatic procurement-portal scraping and automatic bid submission are out of scope for the initial release.
- AI output is advisory. Users must review extracted requirements, evidence matches, and generated drafts.
- The application must not claim legal eligibility, guarantee compliance, or predict bid-winning probability.

## Proposed technology stack
| Layer | Proposed technology |
|---|---|
| Frontend | React, TypeScript, Tailwind CSS, shadcn/ui |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| AI | Gemini API (model/version to be selected and verified during implementation) |
| PDF processing | PyMuPDF; OCR fallback to be selected after testing |
| Retrieval | Embeddings + pgvector (optional MVP component) |
| Charts | Recharts |
| Frontend hosting | Vercel |
| Backend hosting | Render or equivalent |
| Version control | Git and GitHub |

## Repository map
- `docs/`: project charter, SRS, project plan, architecture, HCI, AI design, implementation, QA, deployment and academic report.
- `prompts/`: versioned prompt specifications.
- `frontend/`: React + TypeScript + Vite + Tailwind CSS foundation (Design System, App Shell, Auth UI, Dashboard, Company Profile, Company Documents, Tender Workspace, Compliance Center, Tender Assistant, Proposal Workspace, Vitest suite).
- `backend/`: FastAPI backend (21 SQLAlchemy models, Alembic 0001–0007 migrations, Argon2id/JWT auth, tenant isolation, `StorageAdapter`, PDF validation, PyMuPDF page extraction, Tender CRUD, AI extraction interfaces, Compliance & Evidence Matching, PostgreSQL `tsvector` RAG & Q&A, Proposal Drafting & DOCX Export, `/api/v1` APIs).
- `tests/`: test strategy and starter test locations.
- `sample-data/`: synthetic sample data and test-document guidance.
- `scripts/`: developer utility scripts.

## Getting started
1. Read `docs/01-project-charter/project-charter.md`.
2. Review and approve `docs/02-requirements/SRS.md`.
3. Review `docs/03-project-management/project-management-plan.md`.
4. Approve the HCI design baseline before building screens.
5. Create `.env` from `.env.example`; never commit real secrets.
6. Implement one vertical slice at a time, beginning with secure upload and document text extraction.

## Important
This project is a decision-support tool, not a substitute for procurement professionals, legal counsel, or official procurement authority guidance. Do not upload confidential documents unless the deployment's data handling and access controls have been reviewed.
