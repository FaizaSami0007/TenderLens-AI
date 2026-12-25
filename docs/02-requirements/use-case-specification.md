# Use Case Specification

## 1. Use Case Diagram

```mermaid
flowchart LR
    Guest([Unauthenticated User])
    Officer([Tender Officer])
    Admin([Company Admin])
    Reviewer([Internal Reviewer])
    Owner([Company Owner])
    AI[[Gemini AI / OCR Services]]

    Guest --> UC01[UC-01 Register User]
    Guest --> UC02[UC-02 Login]
    Admin --> UC03[UC-03 Manage Company Profile]
    Admin --> UC04[UC-04 Upload Company Evidence]
    Officer --> UC04
    Officer --> UC05[UC-05 Create Tender Workspace]
    Officer --> UC06[UC-06 Upload Tender Document]
    Officer --> UC07[UC-07 Analyze Tender]
    UC07 --> AI
    Officer --> UC08[UC-08 Review Extracted Requirements]
    Reviewer --> UC08
    Officer --> UC09[UC-09 Match Company Evidence]
    Reviewer --> UC10[UC-10 Review Compliance Gaps]
    Officer --> UC11[UC-11 Ask Tender Questions]
    UC11 --> AI
    Officer --> UC12[UC-12 Generate Proposal Draft]
    UC12 --> AI
    Officer --> UC13[UC-13 Generate Tender Report]
    Owner --> UC13
    Officer --> UC14[UC-14 Manage Deadlines]
    Owner --> UC15[UC-15 Compare Tenders]
```

---

## 2. Detailed Use Case Specifications

### UC-01 — Register User
- **Use Case ID:** `UC-01` | **Name:** Register User
- **Primary Actor:** Unauthenticated User | **Supporting:** Auth Service, Database
- **Preconditions:** User has valid email and is not logged in.
- **Trigger:** User submits registration form.
- **Main Success Flow:** 1. User enters name, email, password, company name. 2. System validates inputs and hashes password. 3. System creates User, Company, and membership. 4. System signs user in and redirects to Dashboard/Onboarding.
- **Alternative Flows:** User registers via workspace invite to join existing company.
- **Exception Flows:** Duplicate email (`409`); weak password/invalid email (`422`).
- **Postconditions:** User and Company records persisted; session active.
- **Related FRs:** `FR-AUTH-001`
- **Acceptance Criteria:** Account created with hashed password; duplicate email rejected.

### UC-02 — Login
- **Use Case ID:** `UC-02` | **Name:** Login
- **Primary Actor:** Registered User | **Supporting:** Auth Service
- **Preconditions:** Active user account exists.
- **Trigger:** User submits login credentials.
- **Main Success Flow:** 1. User enters email/password. 2. System verifies hash. 3. System issues session/token and loads `/auth/me`.
- **Alternative Flows:** User requests password reset (`FR-AUTH-005`) or logs out (`FR-AUTH-003`).
- **Exception Flows:** Wrong credentials or inactive user returns `401` generic error.
- **Postconditions:** Authenticated session established.
- **Related FRs:** `FR-AUTH-002`, `FR-AUTH-003`, `FR-AUTH-004`, `FR-AUTH-005`
- **Acceptance Criteria:** Valid login succeeds; invalid credentials return `401`.

### UC-03 — Manage Company Profile
- **Use Case ID:** `UC-03` | **Name:** Manage Company Profile
- **Primary Actor:** Company Admin | **Supporting:** Tender Officer, Database
- **Preconditions:** User authenticated with company role.
- **Trigger:** User opens Company Profile and edits details or past projects.
- **Main Success Flow:** 1. User updates registration, NTN, address, services, or past projects. 2. System validates and saves scoped to `company_id`. 3. Confirmation shown.
- **Alternative Flows:** User edits or removes an existing past project.
- **Exception Flows:** Invalid field format (`422`); unauthorized role (`403`).
- **Postconditions:** Updated company profile available for matching and drafting.
- **Related FRs:** `FR-COMP-001`, `FR-COMP-002`, `FR-AUTH-006`
- **Acceptance Criteria:** Saved profile and project data persist across reload.

### UC-04 — Upload Company Evidence
- **Use Case ID:** `UC-04` | **Name:** Upload Company Evidence
- **Primary Actor:** Company Admin / Tender Officer | **Supporting:** Private File Storage, Internal Reviewer
- **Preconditions:** Authenticated user belongs to company.
- **Trigger:** User selects evidence file and document type to upload.
- **Main Success Flow:** 1. System validates file type/size. 2. Stores privately with checksum (`Uploaded`). 3. Extracts/records metadata & expiry (`Extracted`). 4. Human reviewer marks `Reviewed` / `Verified`.
- **Alternative Flows:** User searches/filters existing evidence (`FR-COMP-006`).
- **Exception Flows:** Unsupported/oversized file rejected; metadata extraction failure falls back to manual entry.
- **Postconditions:** Evidence stored privately with explicit lifecycle status.
- **Related FRs:** `FR-COMP-003`, `FR-COMP-004`, `FR-COMP-005`, `FR-COMP-006`
- **Acceptance Criteria:** Unreviewed evidence remains non-`Verified` until human review (`BR-003`).

### UC-05 — Create Tender Workspace
- **Use Case ID:** `UC-05` | **Name:** Create Tender Workspace
- **Primary Actor:** Tender Officer | **Supporting:** Database
- **Preconditions:** User authenticated.
- **Trigger:** User clicks "New Tender".
- **Main Success Flow:** 1. User enters title, reference number, procurement authority, jurisdiction, category, optional deadline. 2. System saves `Tender` with `company_id`. 3. Opens tender workspace.
- **Alternative Flows:** User searches/filters Tender Library (`FR-TEND-002`).
- **Exception Flows:** Missing authority/jurisdiction/title (`422`).
- **Postconditions:** Tender workspace ready for PDF upload.
- **Related FRs:** `FR-TEND-001`, `FR-TEND-002`
- **Acceptance Criteria:** Tender appears in company library with authority and jurisdiction recorded (`BR-002`).

### UC-06 — Upload Tender Document
- **Use Case ID:** `UC-06` | **Name:** Upload Tender Document
- **Primary Actor:** Tender Officer | **Supporting:** Private Storage, PDF/OCR Extraction Service
- **Preconditions:** Tender workspace exists for user's company.
- **Trigger:** User uploads a tender PDF.
- **Main Success Flow:** 1. System validates `.pdf`, magic bytes, size, and readability. 2. Stores privately with SHA-256 checksum (`Uploaded`). 3. Extracts page-aware text (and OCR fallback if scanned).
- **Alternative Flows:** Scanned PDF triggers OCR fallback with uncertainty notice.
- **Exception Flows:** Non-PDF, oversized, encrypted, or corrupt PDF rejected with safe guidance (`TC-02`–`TC-04`).
- **Postconditions:** `TenderDocument` stored privately and ready for AI analysis.
- **Related FRs:** `FR-DOC-001`, `FR-DOC-002`
- **Acceptance Criteria:** Valid PDF accepted; invalid PDFs rejected safely without crash.

### UC-07 — Analyze Tender
- **Use Case ID:** `UC-07` | **Name:** Analyze Tender
- **Primary Actor:** Tender Officer | **Supporting:** Gemini AI Service, Validation Service
- **Preconditions:** `TenderDocument` uploaded and text extracted.
- **Trigger:** User clicks "Analyze Tender".
- **Main Success Flow:** 1. System creates async analysis job (`Queued`). 2. Transitions through `Extracting` → `Analyzing` → `Validating`. 3. Validates structured JSON requirements and attaches page/section references. 4. Marks `Completed` and logs `AIAnalysisHistory`.
- **Alternative Flows:** Client polls job status endpoint until completion.
- **Exception Flows:** AI timeout, rate limit, or malformed JSON transitions job to `Failed` with retry option (`TC-11`).
- **Postconditions:** Candidate `TenderRequirement` records persisted with citations.
- **Related FRs:** `FR-AI-001`, `FR-AI-002`, `FR-AI-003`
- **Acceptance Criteria:** Validated requirements saved with page citations (`TC-05`); malformed JSON rejected (`TC-11`).

### UC-08 — Review Extracted Requirements
- **Use Case ID:** `UC-08` | **Name:** Review Extracted Requirements
- **Primary Actor:** Tender Officer / Internal Reviewer | **Supporting:** Database
- **Preconditions:** Candidate requirements exist.
- **Trigger:** User opens Requirements List/Detail view.
- **Main Success Flow:** 1. User inspects requirement text and source snippet/page. 2. User confirms, edits, marks ambiguous, or rejects requirement. 3. System saves review status and reviewer timestamp.
- **Alternative Flows:** User filters by category or `Pending Review` status.
- **Exception Flows:** Unauthorized user receives `403`.
- **Postconditions:** Reviewed requirements ready for matching and reporting.
- **Related FRs:** `FR-AI-004`
- **Acceptance Criteria:** Edits and review statuses persist and reflect in Compliance Center.

### UC-09 — Match Company Evidence
- **Use Case ID:** `UC-09` | **Name:** Match Company Evidence
- **Primary Actor:** Tender Officer | **Supporting:** Matching Service
- **Preconditions:** Requirements and company profile/evidence exist.
- **Trigger:** User clicks "Run Evidence Matching".
- **Main Success Flow:** 1. System compares requirements with company documents/projects. 2. Assigns `Gap Identified` (no match) or `Needs Verification` (candidate/unreviewed/expired). 3. User manually links/confirms reviewed evidence to mark `Matched`.
- **Alternative Flows:** User manually links evidence directly without waiting for auto-suggestion.
- **Exception Flows:** Cross-company evidence link rejected (`403`).
- **Postconditions:** `RequirementEvidence` and `ComplianceResult` records created.
- **Related FRs:** `FR-MATCH-001`, `FR-MATCH-002`
- **Acceptance Criteria:** Unreviewed evidence never auto-marks `Matched` (`TC-09`).

### UC-10 — Review Compliance Gaps
- **Use Case ID:** `UC-10` | **Name:** Review Compliance Gaps
- **Primary Actor:** Internal Reviewer | **Supporting:** Tender Officer
- **Preconditions:** Compliance results exist.
- **Trigger:** Reviewer opens Compliance Center.
- **Main Success Flow:** 1. Reviewer filters `Gap Identified` and `Needs Verification` items. 2. Inspects source references, linked evidence, and expiry warnings. 3. Adds reviewer notes, updates status, and views internal completeness indicator.
- **Alternative Flows:** Export or navigate directly to Tender Report.
- **Exception Flows:** Concurrent edit conflict prompts refresh.
- **Postconditions:** Audit-logged compliance checklist updated.
- **Related FRs:** `FR-CMPL-001`, `FR-CMPL-002`
- **Acceptance Criteria:** Checklist updates recalculate completeness indicator and retain non-legal disclaimer.

### UC-11 — Ask Tender Questions
- **Use Case ID:** `UC-11` | **Name:** Ask Tender Questions
- **Primary Actor:** Tender Officer | **Supporting:** Retrieval Service, Gemini AI
- **Preconditions:** Tender text extracted and chunked.
- **Trigger:** User submits question in Tender AI Assistant.
- **Main Success Flow:** 1. System retrieves top relevant passages. 2. Gemini answers using only retrieved passages. 3. System displays answer with page/section citations.
- **Alternative Flows:** User views prior Q&A history for the tender.
- **Exception Flows:** No relevant passage found → system states tender text does not provide enough information (`TC-08`).
- **Postconditions:** Q&A turn logged with citations.
- **Related FRs:** `FR-QA-001`
- **Acceptance Criteria:** Grounded answers cite pages (`TC-07`); unsupported questions refuse to invent (`TC-08`).

### UC-12 — Generate Proposal Draft
- **Use Case ID:** `UC-12` | **Name:** Generate Proposal Draft
- **Primary Actor:** Tender Officer | **Supporting:** Gemini AI, Company Profile
- **Preconditions:** Tender requirements and company profile exist.
- **Trigger:** User clicks "Generate Proposal Draft" in Bid Workspace.
- **Main Success Flow:** 1. System supplies verified company facts and reviewed requirements. 2. Gemini generates structured outline/draft with `[MISSING: ...]` placeholders for absent facts. 3. User edits and saves draft version.
- **Alternative Flows:** User regenerates a single section.
- **Exception Flows:** AI failure preserves previous draft version and shows retry guidance.
- **Postconditions:** Versioned `ProposalDraft` saved.
- **Related FRs:** `FR-BID-001`
- **Acceptance Criteria:** Missing facts become explicit placeholders (`TC-12`); edits save cleanly.

### UC-13 — Generate Tender Report
- **Use Case ID:** `UC-13` | **Name:** Generate Tender Report
- **Primary Actor:** Tender Officer / Company Owner | **Supporting:** Report Service
- **Preconditions:** Tender has extracted/reviewed data.
- **Trigger:** User opens Reports view or clicks Export.
- **Main Success Flow:** 1. System compiles tender summary, requirements, gaps, review statuses, citations, and caveats. 2. Displays report; optionally exports downloadable file (`FR-REP-002`).
- **Alternative Flows:** Report generated with partial review warning if items remain `Pending Review`.
- **Exception Flows:** Export rendering failure shows safe retry error.
- **Postconditions:** Report displayed/downloaded.
- **Related FRs:** `FR-REP-001`, `FR-REP-002`
- **Acceptance Criteria:** Report matches reviewed state and includes non-legal disclaimer.

### UC-14 — Manage Deadlines
- **Use Case ID:** `UC-14` | **Name:** Manage Deadlines
- **Primary Actor:** Tender Officer | **Supporting:** System
- **Preconditions:** Tender workspace exists.
- **Trigger:** User opens Deadlines view or confirms extracted deadline.
- **Main Success Flow:** 1. System lists AI-extracted (`Unconfirmed`) and manual deadlines. 2. User confirms or edits date/time and reminder preference. 3. System displays upcoming/overdue indicators.
- **Alternative Flows:** Missing deadline in PDF shown as `Unknown / Not Found` (`TC-06`).
- **Exception Flows:** Invalid date format rejected (`422`).
- **Postconditions:** Confirmed deadlines tracked accurately.
- **Related FRs:** `FR-DLN-001`
- **Acceptance Criteria:** Unconfirmed AI dates flagged (`BR-009`); overdue items highlighted.

### UC-15 — Compare Tenders
- **Use Case ID:** `UC-15` | **Name:** Compare Tenders
- **Primary Actor:** Company Owner / Tender Officer | **Supporting:** Database
- **Preconditions:** Company has >= 2 tenders.
- **Trigger:** User selects 2–4 tenders and clicks "Compare".
- **Main Success Flow:** 1. System verifies `company_id` ownership for all selected tenders. 2. Displays side-by-side table of authority, deadline, requirement counts, and completeness.
- **Alternative Flows:** User removes a tender from comparison.
- **Exception Flows:** Unauthorized `tender_id` returns `403`; < 2 tenders shows guidance.
- **Postconditions:** Comparison view rendered.
- **Related FRs:** `FR-CMP-001`
- **Acceptance Criteria:** Only company-owned tenders compared accurately.
