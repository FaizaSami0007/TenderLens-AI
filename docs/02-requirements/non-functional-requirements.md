# Non-Functional Requirements

Quantitative targets marked **[Proposed]** require confirmation during Phase 3 Architecture & Phase 4 Performance Baseline testing.

| ID | Category | Requirement | Target / Measurable Criterion |
|---|---|---|---|
| **NFR-USE-001** | Usability | Core workflow learnability | First-time users complete core usability tasks (`usability-test-script.md`) with >= 80% unassisted completion rate **[Proposed]**. |
| **NFR-USE-002** | Usability | Clear system feedback | All uploads, AI jobs, and form submissions show explicit loading, empty, success, and actionable error states. |
| **NFR-ACC-001** | Accessibility | Keyboard & focus accessibility | All interactive controls are keyboard-navigable with visible focus indicators and semantic HTML/ARIA labels (targeting WCAG 2.1 AA alignment). |
| **NFR-ACC-002** | Accessibility | Non-color status encoding | Matching and processing statuses (`Matched`, `Gap Identified`, `Needs Verification`, `Failed`) always pair color with text labels and icons. |
| **NFR-SEC-001** | Security | Secret isolation | `GEMINI_API_KEY`, `APP_SECRET_KEY`, and DB credentials exist only on the backend; zero secrets in frontend bundle or VCS. |
| **NFR-SEC-002** | Security | Password & session security | Passwords hashed with Argon2id or bcrypt; minimum password length >= 8 characters **[Proposed]**; HTTPS enforced in production; auth cookies/tokens expire and reject invalid signatures. |
| **NFR-SEC-003** | Security | Private file storage & validation | Uploads stored outside public web roots with opaque keys; max upload `20 MB` **[Proposed]**; extension + `%PDF-` magic-byte validation enforced. |
| **NFR-SEC-004** | Security | Tenant isolation | Every protected API endpoint enforces `company_id` ownership verification. |
| **NFR-PRV-001** | Privacy | Data minimization & disclosure | Collect only necessary company/user data; disclose AI-provider data handling and provide user-triggered tender/document deletion. |
| **NFR-PRV-002** | Privacy | Log redaction | Application logs must never record raw PDF text, company credentials, passwords, or API keys. |
| **NFR-PRF-001** | Performance | Standard API responsiveness | Non-AI CRUD API endpoints respond in <= 500 ms (p95) under normal single-company load **[Proposed]**. |
| **NFR-PRF-002** | Performance | Asynchronous AI processing | PDF extraction and Gemini analysis execute asynchronously with status polling so HTTP upload/trigger requests return within <= 3 s **[Proposed]**. |
| **NFR-REL-001** | Reliability | Recoverable failure handling | AI timeouts, rate limits, and malformed JSON responses never crash the server or corrupt DB state; failed jobs expose safe retry. |
| **NFR-MNT-001** | Maintainability | Modular architecture & migrations | Backend follows modular service boundaries (`documents`, `extraction`, `ai`, `matching`, `retrieval`, `reports`), typed schemas, and Alembic migrations. |
| **NFR-SCL-001** | Scalability | Bounded document processing | System supports tender PDFs up to `20 MB` / `150 pages` **[Proposed]** via chunked processing without exhausting worker memory. |
| **NFR-CMP-001** | Compatibility | Browser & responsive support | Supports latest 2 major versions of Chrome, Edge, and Firefox on desktop (1280px+) and responsive tablet/mobile layouts (375px+). |
| **NFR-AUD-001** | Auditability | Review & AI traceability | Persist `model_id`, `prompt_version`, `reviewed_by`, `reviewed_at`, and source `page_no`/`section_ref` for all extracted/reviewed records. |
| **NFR-INT-001** | Data Integrity | Referential & checksum integrity | Foreign keys enforced in PostgreSQL; SHA-256 checksums stored for uploaded tender and evidence files. |
| **NFR-AIT-001** | AI Transparency | Advisory framing & uncertainty | AI outputs are labeled as candidate/advisory; ambiguous items use `unknown`/`Needs Verification` and never claim legal compliance. |
