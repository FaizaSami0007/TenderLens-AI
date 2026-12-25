# 04 — System Architecture

## 1. Architecture Style
TenderLens AI uses a **Modular Monolith** (`ADR-001`): a React/TypeScript SPA (`Vercel`), a single FastAPI backend (`Render`), PostgreSQL (`ADR-004`), and private S3-compatible storage (`ADR-008`).

## 2. Mermaid Architecture Diagrams

### 2.1 System Context
```mermaid
flowchart LR
    User([SME IT User: Admin / Officer / Reviewer]) -->|HTTPS| Web[TenderLens AI Web App]
    Web -->|REST JSON /api/v1| API[FastAPI Modular Monolith]
    API -->|SQL| DB[(PostgreSQL)]
    API -->|Private S3 / Local| Storage[(Private Document Storage)]
    API -->|HTTPS Server-Side| Gemini[[Google Gemini API]]
```

### 2.2 High-Level Component Architecture
```mermaid
flowchart TD
    FE[React + TypeScript + Vite + Tailwind + shadcn/ui] -->|JWT Bearer + Refresh Cookie| GW[FastAPI Router / Auth Middleware]
    GW --> ModAuth[Auth & Tenant Guard]
    GW --> ModComp[Companies & Evidence]
    GW --> ModTend[Tenders & Deadlines]
    GW --> ModJob[Background Job Runner]
    ModJob --> ModExt[PyMuPDF + OCR Extractor]
    ModJob --> ModAI[Gemini AI & Schema Validator]
    GW --> ModMatch[Evidence Matching & Compliance]
    GW --> ModRAG[Retrieval & Tender Q&A]
    GW --> ModRep[Proposal & Report Service]
    ModAuth & ModComp & ModTend & ModJob & ModMatch & ModRAG & ModRep --> DB[(PostgreSQL)]
    ModComp & ModTend & ModExt --> Store[StorageAdapter]
    ModAI & ModRAG --> Gemini[[Gemini API]]
```

### 2.3 Backend Module Architecture
```text
backend/app/
  api/v1/          # Thin HTTP routers, request validation, AuthZ dependencies
  core/            # Config, security, JWT/Argon2, logging redaction, request IDs
  db/              # SQLAlchemy 2.x engine, session, base, Alembic integration
  models/          # 16 PostgreSQL ORM models with company_id ownership
  schemas/         # Pydantic v2 request/response & AI structured output schemas
  services/
    documents/     # Magic-byte/size validation & StorageAdapter (Local / S3)
    extraction/    # PyMuPDF page extractor + low-text OCR fallback
    ai/            # google-genai adapter, prompt registry, Pydantic validator
    matching/      # Conservative matching engine & compliance completeness
    retrieval/     # Page-aware chunker & PostgreSQL tsvector retriever
    reports/       # Proposal draft grounding & report assembler/exporter
```

### 2.4 Document-Processing Workflow
```mermaid
flowchart LR
    U[Upload PDF] --> V{Valid PDF & <= 20MB?}
    V -- No --> E1[Reject 400/413]
    V -- Yes --> S[Store Privately + SHA-256]
    S --> P[PyMuPDF Page Extraction]
    P --> L{Page text < 50 chars?}
    L -- Yes --> O[OCR Fallback + ocr_used=true]
    L -- No --> C[Save document_pages & document_chunks]
    O --> C
```

### 2.5 AI Analysis Workflow
```mermaid
flowchart TD
    J[Create analysis_jobs: Queued] --> EX[Extracting Pages]
    EX --> AN[Gemini Structured Extraction: Analyzing]
    AN --> VAL{Pydantic Schema Valid?}
    VAL -- No --> RT{Retries left?}
    RT -- Yes --> AN
    RT -- No --> FL[Mark Job Failed + Preserve PDF]
    VAL -- Yes --> SV[Persist tender_requirements + ai_analysis_history]
    SV --> OK[Mark Job Completed: Ready for Review]
```

### 2.6 Deployment Architecture
```mermaid
flowchart LR
    Browser[User Browser] -->|HTTPS| Vercel[Vercel: React SPA]
    Vercel -->|HTTPS /api/v1| Render[Render: FastAPI + Uvicorn]
    Render -->|TLS| PG[(Managed PostgreSQL)]
    Render -->|TLS| R2[(Private S3 / R2 Bucket)]
    Render -->|TLS + GEMINI_API_KEY| Gemini[[Google Gemini API]]
```

## 3. Component Responsibilities & Boundaries
| Component | Responsibility | Inputs | Outputs | Failure Behavior | Security Boundary |
|---|---|---|---|---|---|
| **Auth & Tenant Guard** | JWT/Argon2 auth & `company_id` enforcement | Credentials, Bearer token | `CurrentUser(user_id, company_id, role)` | `401` / `403` generic error | Never leaks user existence or cross-tenant data |
| **Document Service** | Validate & store PDFs/evidence | Multipart upload | `storage_key`, `checksum_sha256` | Rejects corrupt/oversized files | Magic-byte check; private non-public storage |
| **Extraction Service** | Page-aware text + OCR fallback | Private PDF bytes | `document_pages` with `page_no` | Marks job `Failed`, retains file | Treats PDF as untrusted data |
| **AI Service** | Versioned prompt calls + Pydantic validation | Untrusted page text | Validated `TenderRequirement`s | Bounded retry → `Failed` | Server-only `GEMINI_API_KEY`; prompt-injection guard |
| **Matching Service** | Conservative evidence comparison | Requirements + Company evidence | `Needs Verification` / `Gap Identified` | Never auto-sets `Matched` | Enforces `BR-004` & `BR-005` deterministically |
| **Retrieval & Q&A** | Chunk search + grounded answers | User question, `tender_id` | Answer + page citations | Explicit "Not found" refusal | Scoped to single `company_id` & `tender_id` |
| **Report & Proposal** | Assemble drafts & reports | Reviewed DB records | Markdown/PDF report, `ProposalDraft` | Safe error without data loss | Inserts `[MISSING: ...]` placeholders; disclaimers |
| **Compliance & Evidence Matching (Phase 8)** | Deterministic candidate suggestions, evidence linking, human assessment, audit trail | `TenderRequirement`, `CompanyDocument`, `DocumentPage` | `CandidateEvidenceResponse`, `RequirementEvidence`, `ComplianceResult`, `ComplianceAuditHistory` | Strict 422 validation (`BR-004`/`BR-005`) | Tenant-isolated; never auto-marks `Matched` |
| **Tender Assistant & Retrieval (Phase 9)** | Page-preserving chunking, PostgreSQL lexical retrieval, citation validation, Q&A persistence | `DocumentPage`, `DocumentChunk`, `TenderRequirement` | `TenderConversation`, `TenderMessage`, validated citations | `provider_unavailable` / `503` without duplicate msgs | Untrusted-source delimiters; user+tender+company isolation |
| **Proposal Workspace & Export (Phase 10)** | Deterministic 13-section drafting, compliance response matrix, immutable snapshots, OOXML `.docx` stream | `Company`, `CompanyProject`, `TenderRequirement`, `ComplianceResult` | `ProposalSection`, `ProposalComplianceResponse`, `ProposalDraft`, `.docx` bytes | `409 EDIT_CONFLICT` / `422 REVIEW_PREREQUISITES_NOT_MET` | Private export stream; no fabricated facts; XML-escaped |
