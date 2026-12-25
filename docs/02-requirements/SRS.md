# 02 — Software Requirements Specification (SRS)

## 1. Purpose & Document Map
This SRS establishes the complete, implementation-ready requirements baseline for **TenderLens AI — AI-Powered Tender Intelligence & Bid Preparation Platform**. Detailed specifications are organized into the following linked artifacts:

- **Scope & MVP Boundary:** [MVP-scope.md](MVP-scope.md)
- **Stakeholders & Personas:** [stakeholder-analysis.md](stakeholder-analysis.md), [user-personas.md](user-personas.md)
- **Use Cases:** [use-case-specification.md](use-case-specification.md) (`UC-01` through `UC-15`)
- **Functional Requirements:** [functional-requirements.md](functional-requirements.md) (`30` FRs: `23` Must, `6` Should, `1` Could)
- **Non-Functional Requirements:** [non-functional-requirements.md](non-functional-requirements.md) (`19` NFRs across 12 quality categories)
- **Business Rules:** [business-rules.md](business-rules.md) (`BR-001` through `BR-011`)
- **Data Requirements:** [data-dictionary.md](data-dictionary.md) (`13` entities with `company_id` isolation)
- **Error & Exception Handling:** [error-handling-requirements.md](error-handling-requirements.md) (`ERR-001` through `ERR-017`)
- **Traceability:** [requirements-traceability-matrix.md](requirements-traceability-matrix.md)

## 2. Product Perspective
TenderLens AI is a modular-monolith web application (React/TypeScript frontend, FastAPI backend, PostgreSQL database, private file storage, PyMuPDF/OCR extraction, and server-side Gemini AI integration) designed for small and medium IT/software companies, initially targeting Pakistan.

The system is strictly an **advisory decision-support platform**:
- Procurement authority and jurisdiction are recorded per tender (`BR-002`); rules from Federal PPRA, KPPRA, or provincial authorities are never conflated.
- Readiness/completeness indicators measure internal evidence and workflow progress only (`BR-010`).
- The system never guarantees legal eligibility, official compliance, or tender-winning probability.

## 3. User Classes
- **Company Admin:** manages workspace, company profile, user roles, and evidence verification.
- **Tender Officer:** creates tender workspaces, uploads PDFs, reviews extracted requirements, links evidence, asks Q&A, and prepares proposal drafts.
- **Internal Reviewer:** verifies evidence links, reviews `Needs Verification` items, and approves compliance checklists and reports.

For the initial student MVP, a single authenticated user may hold `Company Admin` permissions while preserving role-ready `CompanyMembership` data structures.

## 4. Matching & Lifecycle Semantics
- **Company Evidence Lifecycle:** `Uploaded` → `Extracted` → `Reviewed` → `Verified` (`BR-003`).
- **Tender Processing Lifecycle:** `Uploaded` → `Queued` → `Extracting` → `Analyzing` → `Validating` → `Completed` / `Failed`.
- **Compliance Matching States:**
  - **Matched:** relevant company evidence has been linked **and** human-reviewed (`BR-004`). Semantic similarity alone never produces `Matched`.
  - **Gap Identified:** no suitable evidence is linked or linked evidence does not satisfy the requirement.
  - **Needs Verification:** candidate evidence is unreviewed, expired (`BR-005`), incomplete, or ambiguous.

## 5. Acceptance & Change Control
A requirement is accepted only when its acceptance criteria pass and its mapped tests in `docs/07-testing/test-plan.md` pass. Any change to scope, requirements, data model, or API contracts must be logged in `docs/change-log.md` and `docs/decision-log.md`.
