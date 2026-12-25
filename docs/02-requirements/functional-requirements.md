# Functional Requirements Catalogue

All functional requirements use the convention `FR-<MODULE>-<NNN>`. Counts: **30 total** (**23 Must**, **6 Should**, **1 Could**).

---

## Module A: Authentication & User Management

### FR-AUTH-001 — Register User
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-001` |
| **Name** | Register User |
| **Description** | Allow a new user to create an account and initial company workspace or join an authorized workspace. |
| **Priority** | Must |
| **Actor** | Unauthenticated User |
| **Preconditions** | User has a valid email address and is not signed in. |
| **Main behavior** | Accept full name, email, password, and initial company name (or workspace invite); hash password securely; create User and Company membership; return authenticated session/token. |
| **Validation** | Email format valid and unique; password meets minimum complexity (`NFR-SEC-002`); required fields non-empty. |
| **Exception behavior** | Duplicate email returns `409 Conflict` with safe message; invalid input returns `422` field errors. |
| **Acceptance criteria** | Valid registration creates user + company record with hashed password and rejects duplicate email. |
| **Dependencies** | None |

### FR-AUTH-002 — User Login
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-002` |
| **Name** | User Login |
| **Description** | Authenticate an existing active user and establish an authenticated session. |
| **Priority** | Must |
| **Actor** | Registered User |
| **Preconditions** | User account exists and `is_active = true`. |
| **Main behavior** | Verify email and password against stored hash; issue session/token scoped to user and company; record login timestamp. |
| **Validation** | Non-empty email and password; rate-limit repeated failed attempts. |
| **Exception behavior** | Invalid credentials or inactive account return `401 Unauthorized` with generic message (no user enumeration). |
| **Acceptance criteria** | Valid credentials succeed; invalid password or inactive user fails with `401`. |
| **Dependencies** | `FR-AUTH-001` |

### FR-AUTH-003 — User Logout
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-003` |
| **Name** | User Logout |
| **Description** | Terminate the current user session or invalidate active client credentials. |
| **Priority** | Must |
| **Actor** | Authenticated User |
| **Preconditions** | User holds an active session/token. |
| **Main behavior** | Clear session cookie/revoke token on logout and redirect client to login state. |
| **Validation** | Valid authenticated context. |
| **Exception behavior** | Expired/missing session still clears client state cleanly without server crash. |
| **Acceptance criteria** | Subsequent requests using the logged-out session are rejected with `401`. |
| **Dependencies** | `FR-AUTH-002` |

### FR-AUTH-004 — Current User Identity
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-004` |
| **Name** | Current User Identity |
| **Description** | Retrieve the authenticated user's profile, role, and active `company_id` via `/auth/me`. |
| **Priority** | Must |
| **Actor** | Authenticated User |
| **Preconditions** | Valid active session/token. |
| **Main behavior** | Return user `id`, `full_name`, `email`, `role`, and `company_id` without sensitive fields (`password_hash`). |
| **Validation** | Token/session signature and expiry verified. |
| **Exception behavior** | Missing/expired token returns `401 Unauthorized`. |
| **Acceptance criteria** | `GET /api/v1/auth/me` returns user + company context for valid session and `401` otherwise. |
| **Dependencies** | `FR-AUTH-002` |

### FR-AUTH-005 — Password Recovery
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-005` |
| **Name** | Password Recovery |
| **Description** | Allow a user to request a time-limited password reset and set a new password. |
| **Priority** | Should |
| **Actor** | Registered User |
| **Preconditions** | User has an account email. |
| **Main behavior** | Generate single-use expiring reset token; upon verification, update `password_hash` and invalidate prior tokens. |
| **Validation** | Token valid and unexpired; new password meets complexity rules. |
| **Exception behavior** | Always return generic confirmation on request to prevent email enumeration; reject expired/used tokens with `400`. |
| **Acceptance criteria** | Valid reset token updates password; expired/reused token is rejected. |
| **Dependencies** | `FR-AUTH-001` |

### FR-AUTH-006 — Role-Based Authorization & Company Workspace Membership
| Field | Specification |
|---|---|
| **ID** | `FR-AUTH-006` |
| **Name** | Role-Based Authorization & Company Isolation |
| **Description** | Enforce role permissions (`Company Admin`, `Tender Officer`, `Reviewer`) and strict `company_id` isolation on all protected resources. |
| **Priority** | Must |
| **Actor** | Authenticated User, System |
| **Preconditions** | User belongs to a company workspace with an assigned role. |
| **Main behavior** | Verify `company_id` ownership and role capability on every protected endpoint before returning or mutating data (`BR-001`). |
| **Validation** | Resource `company_id` matches authenticated user's `company_id`. |
| **Exception behavior** | Cross-company or unauthorized role access returns `403 Forbidden` (or `404` where appropriate) and logs security event without payload leakage. |
| **Acceptance criteria** | Attempting to read/modify another company's tender or document is denied (`TC-10`). |
| **Dependencies** | `FR-AUTH-004` |

---

## Module B & C: Company Profile & Evidence Management

### FR-COMP-001 — Create and Update Company Profile
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-001` |
| **Name** | Create and Update Company Profile |
| **Description** | Allow authorized users to create, view, and update their company's profile (name, registration/NTN/tax numbers, address, contact details, services, capabilities, and team summary). |
| **Priority** | Must |
| **Actor** | Company Admin, Tender Officer |
| **Preconditions** | User is authenticated and belongs to the company. |
| **Main behavior** | Persist validated company fields scoped to `company_id`; do not require optional sensitive fields unless needed. |
| **Validation** | Company name required; email/URL/date formats validated where provided. |
| **Exception behavior** | Invalid field formats return `422` with clear field messages. |
| **Acceptance criteria** | Saved profile data persists and renders accurately on reload. |
| **Dependencies** | `FR-AUTH-006` |

### FR-COMP-002 — Manage Company Past Projects & Capabilities
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-002` |
| **Name** | Manage Company Past Projects |
| **Description** | Allow users to add, edit, list, and delete past project records (title, client, scope, value, completion date, description) as structured evidence. |
| **Priority** | Must |
| **Actor** | Company Admin, Tender Officer |
| **Preconditions** | Company profile exists. |
| **Main behavior** | Store project records linked to `company_id` for use in evidence matching and proposal drafting. |
| **Validation** | Title and description required; numeric value >= 0 if provided. |
| **Exception behavior** | Missing required fields return `422`. |
| **Acceptance criteria** | Created past projects appear in company profile and are available to matching/proposal services. |
| **Dependencies** | `FR-COMP-001` |

### FR-COMP-003 — Upload Company Evidence Document
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-003` |
| **Name** | Upload Company Evidence Document |
| **Description** | Allow users to upload supporting company documents (certificates, tax filings, registration, financial statements) into private storage. |
| **Priority** | Must |
| **Actor** | Company Admin, Tender Officer |
| **Preconditions** | User is authenticated and authorized for the company. |
| **Main behavior** | Validate file type and size; store privately with opaque storage key and SHA-256 checksum; create `CompanyDocument` record with status `Uploaded`. |
| **Validation** | Allowed types (PDF, PNG, JPEG, DOCX as configured); size <= `MAX_UPLOAD_MB` (default 20 MB); magic-byte check. |
| **Exception behavior** | Unsupported, corrupt, or oversized file rejected with `400`/`413` and clear guidance. |
| **Acceptance criteria** | Valid evidence file is stored outside public web root and listed with status `Uploaded`. |
| **Dependencies** | `FR-COMP-001` |

### FR-COMP-004 — Classify and Extract Evidence Metadata & Expiry
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-004` |
| **Name** | Extract Evidence Metadata & Expiry |
| **Description** | Record document type, issue date, and expiry date (via user input or assisted metadata extraction) and transition extracted items to `Extracted`. |
| **Priority** | Must |
| **Actor** | System, Company Admin |
| **Preconditions** | `CompanyDocument` exists in `Uploaded` state. |
| **Main behavior** | Capture `document_type`, `issue_date`, `expiry_date`; flag expired documents (`expiry_date < today`). |
| **Validation** | `expiry_date >= issue_date` when both provided. |
| **Exception behavior** | Failed metadata extraction leaves file intact with `Uploaded` status and prompts manual metadata entry. |
| **Acceptance criteria** | Document metadata and expiry warnings display accurately; status transitions to `Extracted` without auto-verifying (`BR-003`). |
| **Dependencies** | `FR-COMP-003` |

### FR-COMP-005 — Evidence Lifecycle Review & Verification
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-005` |
| **Name** | Evidence Review & Verification |
| **Description** | Enforce distinct evidence states (`Uploaded`, `Extracted`, `Reviewed`, `Verified`) requiring explicit human confirmation for `Reviewed` and `Verified`. |
| **Priority** | Must |
| **Actor** | Company Admin, Internal Reviewer |
| **Preconditions** | `CompanyDocument` exists. |
| **Main behavior** | Allow authorized user to transition evidence to `Reviewed` or `Verified`, recording `reviewed_by` and `reviewed_at`. |
| **Validation** | Only human action can set `Reviewed` or `Verified` (`BR-003`). |
| **Exception behavior** | Automated processes attempting to set `Verified` are rejected. |
| **Acceptance criteria** | Unreviewed evidence cannot produce `Matched` status in compliance matching (`TC-09`). |
| **Dependencies** | `FR-COMP-004` |

### FR-COMP-006 — Search and Filter Company Evidence
| Field | Specification |
|---|---|
| **ID** | `FR-COMP-006` |
| **Name** | Search Company Evidence |
| **Description** | Allow users to search company evidence by filename, document type, verification status, and expiry state. |
| **Priority** | Should |
| **Actor** | Authenticated User |
| **Preconditions** | Company has uploaded evidence documents. |
| **Main behavior** | Filter and return matching `CompanyDocument` records scoped to `company_id`. |
| **Validation** | Valid query/filter parameters. |
| **Exception behavior** | Empty result returns clear empty-state message. |
| **Acceptance criteria** | Filtering by `Verified` or `Expired` returns only matching company documents. |
| **Dependencies** | `FR-COMP-003` |

---

## Module D: Tender Management & Document Pipeline

### FR-TEND-001 — Create Tender Workspace
| Field | Specification |
|---|---|
| **ID** | `FR-TEND-001` |
| **Name** | Create Tender Workspace |
| **Description** | Allow users to create a tender workspace recording title, reference number, procurement authority, jurisdiction, category, and optional submission deadline. |
| **Priority** | Must |
| **Actor** | Tender Officer, Company Admin |
| **Preconditions** | User is authenticated. |
| **Main behavior** | Create `Tender` record owned by `company_id` (`BR-001`) with `authority` and `jurisdiction` (`BR-002`) and initial status. |
| **Validation** | Title, procurement authority, and jurisdiction required. |
| **Exception behavior** | Missing required fields return `422` validation errors. |
| **Acceptance criteria** | Created tender appears in the company's tender library with authority and jurisdiction displayed. |
| **Dependencies** | `FR-AUTH-006` |

### FR-TEND-002 — Search, Filter, and Manage Tender Library
| Field | Specification |
|---|---|
| **ID** | `FR-TEND-002` |
| **Name** | Search and Manage Tender Library |
| **Description** | Allow users to list, search, filter (by status, authority, jurisdiction), view, and delete/archive their company's tender records. |
| **Priority** | Must |
| **Actor** | Authenticated User |
| **Preconditions** | User is authenticated. |
| **Main behavior** | Query `Tender` records scoped strictly to `company_id` with pagination, search, and filters. |
| **Validation** | Valid pagination and filter parameters. |
| **Exception behavior** | Non-existent or other-company `tender_id` returns `404`/`403`. |
| **Acceptance criteria** | Users can search by title/reference and filter by status; other companies' tenders are never returned. |
| **Dependencies** | `FR-TEND-001` |

### FR-DOC-001 — Upload and Validate Tender PDF
| Field | Specification |
|---|---|
| **ID** | `FR-DOC-001` |
| **Name** | Upload Tender PDF |
| **Description** | Allow users to upload a tender PDF into a tender workspace, validating file type, magic bytes, size, and integrity. |
| **Priority** | Must |
| **Actor** | Tender Officer |
| **Preconditions** | Tender workspace exists and belongs to user's company. |
| **Main behavior** | Validate `.pdf` extension, `%PDF-` magic header, size <= `MAX_UPLOAD_MB`, and non-corrupt/non-encrypted readability; store privately with SHA-256 checksum; set tender status `Uploaded`. |
| **Validation** | Must be a valid, unencrypted PDF within size limit. |
| **Exception behavior** | Non-PDF (`TC-02`), oversized (`TC-03`), corrupt (`TC-04`), or password-protected PDF returns clear error guidance without crashing. |
| **Acceptance criteria** | Valid PDF creates `TenderDocument` in private storage; invalid/oversized/corrupt PDFs are rejected safely. |
| **Dependencies** | `FR-TEND-001` |

### FR-DOC-002 — Extract Page-Aware PDF Text (with OCR Fallback)
| Field | Specification |
|---|---|
| **ID** | `FR-DOC-002` |
| **Name** | Extract Page-Aware PDF Text |
| **Description** | Extract text from uploaded tender PDFs while preserving 1-based page numbers, and detect low-text/scanned pages for OCR fallback. |
| **Priority** | Must |
| **Actor** | System (Document Processing Service) |
| **Preconditions** | Valid `TenderDocument` exists in `Uploaded` state. |
| **Main behavior** | Run PyMuPDF extraction per page; detect pages with insufficient extractable text and invoke OCR fallback when configured; flag OCR-derived pages with uncertainty notice. |
| **Validation** | Extracted text segments retain `page_no` metadata. |
| **Exception behavior** | Unreadable/corrupt PDF or OCR failure retains file, sets status `Failed`, and presents retry/manual-review guidance. |
| **Acceptance criteria** | Text-based PDFs extract with accurate page boundaries; scanned pages trigger OCR fallback or explicit uncertainty warning. |
| **Dependencies** | `FR-DOC-001` |

---

## Module E & F: Tender Document Analysis & AI Requirement Review

### FR-AI-001 — Trigger and Track Tender Analysis Job
| Field | Specification |
|---|---|
| **ID** | `FR-AI-001` |
| **Name** | Trigger and Track Analysis Job |
| **Description** | Start an asynchronous tender analysis job and expose live processing status (`Uploaded`, `Queued`, `Extracting`, `Analyzing`, `Validating`, `Completed`, `Failed`). |
| **Priority** | Must |
| **Actor** | Tender Officer, System |
| **Preconditions** | `TenderDocument` is uploaded. |
| **Main behavior** | Enqueue analysis job, return `job_id`, update status transitions deterministically, and record `AIAnalysisHistory` (model ID, prompt version, status, timestamps). |
| **Validation** | Prevent duplicate concurrent analysis runs on the same document. |
| **Exception behavior** | AI timeout, rate limit, or malformed output transitions job to `Failed` (`BR-011`) with safe retry option. |
| **Acceptance criteria** | Calling analyze returns `job_id`; status endpoint reports transitions through `Completed` or `Failed`. |
| **Dependencies** | `FR-DOC-002` |

### FR-AI-002 — Extract Structured Candidate Requirements
| Field | Specification |
|---|---|
| **ID** | `FR-AI-002` |
| **Name** | Extract Structured Candidate Requirements |
| **Description** | Use server-side Gemini AI with versioned prompts to extract candidate requirements across eligibility, technical, financial, supporting documents, deadlines, evaluation criteria, and scope/deliverables, validating output against strict JSON schemas. |
| **Priority** | Must |
| **Actor** | System (AI Service) |
| **Preconditions** | Page-aware text extraction succeeded. |
| **Main behavior** | Send chunked/page-tagged untrusted text (`BR-007`) to Gemini; validate JSON schema (category, requirement text, mandatory flag `true/false/unknown`, confidence, review flag); persist `TenderRequirement` records. |
| **Validation** | Strict schema validation rejects malformed JSON (`TC-11`). |
| **Exception behavior** | Malformed JSON triggers bounded retry or `Failed` status; never persists unvalidated records. |
| **Acceptance criteria** | Validated requirements are persisted with categories and `unknown` for ambiguous mandatory status (`TC-05`, `TC-06`, `TC-11`). |
| **Dependencies** | `FR-AI-001` |

### FR-AI-003 — Preserve Source Page and Section References
| Field | Specification |
|---|---|
| **ID** | `FR-AI-003` |
| **Name** | Preserve Source References |
| **Description** | Attach source page number, section reference, and short supporting quotation to every extracted requirement where present in the source text. |
| **Priority** | Must |
| **Actor** | System |
| **Preconditions** | Requirements extracted from page-aware text. |
| **Main behavior** | Persist `page_no`, `section_ref`, and `source_quote` on `TenderRequirement`; display alongside requirement text in UI. |
| **Validation** | `page_no` must fall within document page bounds or be `null`/`unknown`. |
| **Exception behavior** | Missing section reference is marked `Not specified` rather than fabricated (`BR-006`). |
| **Acceptance criteria** | Every extracted requirement displays verifiable page reference and source snippet (`TC-05`). |
| **Dependencies** | `FR-AI-002` |

### FR-AI-004 — Review, Edit, Confirm, or Reject Extracted Requirements
| Field | Specification |
|---|---|
| **ID** | `FR-AI-004` |
| **Name** | Review Extracted Requirements |
| **Description** | Allow users to inspect, edit text/category/mandatory status, mark as ambiguous, confirm, or reject AI-extracted candidate requirements. |
| **Priority** | Must |
| **Actor** | Tender Officer, Internal Reviewer |
| **Preconditions** | Extracted requirements exist for the tender. |
| **Main behavior** | Update `TenderRequirement` fields and `review_status` (`Pending Review`, `Confirmed`, `Edited`, `Ambiguous`, `Rejected`) with reviewer identity and timestamp. |
| **Validation** | Valid `review_status` transition; non-empty requirement text when confirmed. |
| **Exception behavior** | Unauthorized edits rejected with `403`. |
| **Acceptance criteria** | User edits persist and updated review status is reflected in Compliance Center and Reports. |
| **Dependencies** | `FR-AI-002` |

---

## Module G & H: Evidence Matching & Compliance Center

### FR-MATCH-001 — Match Requirements Against Company Evidence
| Field | Specification |
|---|---|
| **ID** | `FR-MATCH-001` |
| **Name** | Match Requirements with Company Evidence |
| **Description** | Compare tender requirements against company profile, projects, and evidence documents, assigning `Matched`, `Gap Identified`, or `Needs Verification` with rationale. |
| **Priority** | Must |
| **Actor** | System, Tender Officer |
| **Preconditions** | Tender requirements exist; company profile/evidence exists. |
| **Main behavior** | Generate candidate `RequirementEvidence` links and `ComplianceResult` status: `Gap Identified` if no relevant evidence; `Needs Verification` if evidence is unreviewed, expired, or AI-suggested only (`BR-004`, `BR-005`). |
| **Validation** | Automated matching must **never** assign `Matched` without prior human review (`BR-004`). |
| **Exception behavior** | Empty evidence library marks requirements `Gap Identified` with clear guidance. |
| **Acceptance criteria** | Unreviewed evidence produces `Needs Verification` (`TC-09`); missing evidence produces `Gap Identified`. |
| **Dependencies** | `FR-AI-002`, `FR-COMP-005` |

### FR-MATCH-002 — Manual Evidence Linking & Status Override
| Field | Specification |
|---|---|
| **ID** | `FR-MATCH-002` |
| **Name** | Manual Evidence Linking & Override |
| **Description** | Allow authorized users to manually link/unlink company documents or past projects to a requirement and set `Matched`, `Gap Identified`, or `Needs Verification` with rationale. |
| **Priority** | Must |
| **Actor** | Tender Officer, Internal Reviewer |
| **Preconditions** | Requirement and company evidence belong to the same `company_id`. |
| **Main behavior** | Create/update `RequirementEvidence` and `ComplianceResult` recording `reviewed_by`, `reviewed_at`, and `rationale`. |
| **Validation** | Linked evidence must belong to the same company; setting `Matched` requires linking reviewed/verified evidence or explicit reviewer rationale. |
| **Exception behavior** | Cross-company evidence linking rejected with `403`. |
| **Acceptance criteria** | Reviewer can link verified evidence, mark `Matched`, and see audit trail updated. |
| **Dependencies** | `FR-MATCH-001` |

### FR-CMPL-001 — Maintain Compliance Checklist with Audit History
| Field | Specification |
|---|---|
| **ID** | `FR-CMPL-001` |
| **Name** | Compliance Checklist & Audit History |
| **Description** | Provide a centralized checklist of all active tender requirements showing linked evidence, missing documents, uncertain conditions, reviewer notes, and review history. |
| **Priority** | Must |
| **Actor** | Internal Reviewer, Tender Officer |
| **Preconditions** | Compliance matching has been run or requirements exist. |
| **Main behavior** | Display filterable checklist (`Matched`, `Gap Identified`, `Needs Verification`); allow adding reviewer notes and updating statuses with immutable audit history. |
| **Validation** | Rejected requirements excluded or clearly separated from active compliance counts. |
| **Exception behavior** | Concurrent edit conflict handled safely with clear refresh prompt. |
| **Acceptance criteria** | Reviewer notes and status changes persist with reviewer ID and timestamp. |
| **Dependencies** | `FR-MATCH-002` |

### FR-CMPL-002 — Internal Workflow Completeness Indicator
| Field | Specification |
|---|---|
| **ID** | `FR-CMPL-002` |
| **Name** | Internal Readiness / Completeness Indicator |
| **Description** | Compute and display counts of `Matched`, `Gap Identified`, and `Needs Verification` items and an internal workflow completeness percentage with a mandatory non-legal disclaimer. |
| **Priority** | Must |
| **Actor** | System |
| **Preconditions** | Compliance checklist has at least one active requirement. |
| **Main behavior** | Deterministically calculate `(Matched count / Total active requirements) * 100` and display alongside explicit disclaimer (`BR-010`). |
| **Validation** | Division-by-zero guarded when 0 active requirements exist (show `N/A` or `0%`). |
| **Exception behavior** | Never display percentage without the advisory/non-legal disclaimer. |
| **Acceptance criteria** | Counts and percentage update deterministically as checklist items change; disclaimer is always visible. |
| **Dependencies** | `FR-CMPL-001` |

---

## Module I & J: Tender AI Assistant & Bid Preparation

### FR-QA-001 — Ask Source-Grounded Tender Questions
| Field | Specification |
|---|---|
| **ID** | `FR-QA-001` |
| **Name** | Source-Grounded Tender Q&A |
| **Description** | Allow users to ask natural-language questions about an uploaded tender and receive answers grounded strictly in retrieved tender passages with page/section citations. |
| **Priority** | Should |
| **Actor** | Tender Officer, Internal Reviewer |
| **Preconditions** | Tender text has been extracted and indexed/chunked. |
| **Main behavior** | Retrieve top relevant chunks; prompt Gemini using only retrieved context (`BR-007`); return answer with page/section citations and conversation history. |
| **Validation** | Citations must reference valid extracted chunks/pages. |
| **Exception behavior** | If no relevant passage supports an answer, explicitly state that the available tender text does not provide enough information (`TC-08`). |
| **Acceptance criteria** | Answered questions cite source pages (`TC-07`); unsupported questions return explicit not-found response (`TC-08`). |
| **Dependencies** | `FR-DOC-002` |

### FR-BID-001 — Generate Editable Proposal Draft
| Field | Specification |
|---|---|
| **ID** | `FR-BID-001` |
| **Name** | Generate Editable Proposal Draft |
| **Description** | Generate an editable proposal outline/draft (project understanding, proposed solution, technical approach, methodology, timeline, team, testing/maintenance) grounded in verified company facts and tender requirements. |
| **Priority** | Should |
| **Actor** | Tender Officer, Internal Reviewer |
| **Preconditions** | Tender requirements and company profile exist. |
| **Main behavior** | Generate versioned `ProposalDraft` using only verified company profile/project facts; insert explicit `[MISSING: ...]` placeholders for absent facts (`BR-008`); allow rich-text/markdown editing and saving versions. |
| **Validation** | Draft must include review-before-submission notice. |
| **Exception behavior** | AI failure leaves existing saved draft versions intact and notifies user. |
| **Acceptance criteria** | Missing company facts appear as explicit placeholders rather than fabricated claims (`TC-12`); user edits save cleanly. |
| **Dependencies** | `FR-COMP-001`, `FR-AI-004` |

---

## Module K & L: Reports, Deadlines & Comparison

### FR-REP-001 — Generate Grounded Tender Analysis Report
| Field | Specification |
|---|---|
| **ID** | `FR-REP-001` |
| **Name** | Generate Tender Analysis Report |
| **Description** | Assemble a structured report containing tender summary, authority/jurisdiction, extracted requirements, eligibility/technical/financial overview, evidence gaps, review status, source references, and advisory caveats. |
| **Priority** | Must |
| **Actor** | Tender Officer, Company Owner, System |
| **Preconditions** | Tender has completed extraction/analysis (or partial reviewed records). |
| **Main behavior** | Deterministically compile reviewed requirements, compliance results, deadlines, and citations into a readable report view. |
| **Validation** | Report must reflect current reviewed states and include non-legal disclaimer (`BR-010`). |
| **Exception behavior** | If report assembly fails, return safe error without corrupting tender data. |
| **Acceptance criteria** | Report accurately reflects tender requirements, gaps, citations, and caveats. |
| **Dependencies** | `FR-CMPL-001` |

### FR-REP-002 — Export Tender Analysis Report
| Field | Specification |
|---|---|
| **ID** | `FR-REP-002` |
| **Name** | Export Tender Analysis Report |
| **Description** | Allow users to download the Tender Analysis Report in a portable format (PDF or Markdown/HTML). |
| **Priority** | Should |
| **Actor** | Tender Officer, Company Owner |
| **Preconditions** | Tender analysis report is available (`FR-REP-001`). |
| **Main behavior** | Render and stream downloadable report file with company-scoped authorization check. |
| **Validation** | User authorized for `tender_id`. |
| **Exception behavior** | Export rendering error returns clear retry message. |
| **Acceptance criteria** | Downloaded file opens cleanly and matches on-screen report content. |
| **Dependencies** | `FR-REP-001` |

### FR-DLN-001 — Track Tender Deadlines & Milestones
| Field | Specification |
|---|---|
| **ID** | `FR-DLN-001` |
| **Name** | Track Deadlines & Milestones |
| **Description** | Track submission deadlines and key tender milestones (pre-bid meeting, clarification cutoff, bid opening) with confirmation status, reminder preferences, and overdue indicators. |
| **Priority** | Should |
| **Actor** | Tender Officer, Company Admin |
| **Preconditions** | Tender workspace exists. |
| **Main behavior** | Display AI-extracted deadlines as `Unconfirmed` until confirmed (`BR-009`); allow manual add/edit/confirm; compute upcoming/overdue indicators. |
| **Validation** | Valid ISO datetime/timezone; source page retained if extracted. |
| **Exception behavior** | Missing deadline in PDF marked `Unknown / Not Found` (`TC-06`). |
| **Acceptance criteria** | Confirmed deadlines show accurate countdown/overdue status; unconfirmed AI dates are visibly flagged. |
| **Dependencies** | `FR-TEND-001`, `FR-AI-002` |

### FR-CMP-001 — Compare Multiple Tenders
| Field | Specification |
|---|---|
| **ID** | `FR-CMP-001` |
| **Name** | Compare Multiple Tenders |
| **Description** | Allow users to select 2–4 tenders within their company and compare authorities, deadlines, key requirements, and internal completeness side-by-side. |
| **Priority** | Could |
| **Actor** | Company Owner, Tender Officer |
| **Preconditions** | Company has at least 2 tenders. |
| **Main behavior** | Fetch summary metadata and compliance counts for selected `tender_id`s scoped to `company_id` and render comparison table. |
| **Validation** | All selected tenders belong to user's company; 2 <= count <= 4. |
| **Exception behavior** | Fewer than 2 tenders shows guidance; unauthorized `tender_id` returns `403`. |
| **Acceptance criteria** | Side-by-side table accurately displays selected tender summaries and readiness counts. |
| **Dependencies** | `FR-TEND-002`, `FR-CMPL-002` |
