# Error & Exception Handling Requirements

Every error condition must produce a **safe, user-understandable message**, a **request ID** (for server errors), and a **safe recovery path** without exposing stack traces, internal paths, or API secrets.

| Error ID | Scenario | Detection Point | User-Facing Response | System / Recovery Behavior | Related FR / TC |
|---|---|---|---|---|---|
| **ERR-001** | Invalid / Unsupported File Type | Upload API (`FR-DOC-001`, `FR-COMP-003`) | "Unsupported file format. Please upload a valid PDF document." | Reject with `400`/`415`; do not store file. | `FR-DOC-001`, `TC-02` |
| **ERR-002** | Oversized PDF | Upload API | "File exceeds the 20 MB upload limit. Please compress or split the document." | Reject with `413 Payload Too Large` before full buffering. | `FR-DOC-001`, `TC-03` |
| **ERR-003** | Corrupt PDF | Upload / Extraction (`FR-DOC-002`) | "This PDF appears damaged or unreadable. Please re-export or upload a valid copy." | Reject or mark job `Failed`; retain no partial broken analysis. | `FR-DOC-002`, `TC-04` |
| **ERR-004** | Encrypted / Password-Protected PDF | Upload / Extraction | "This PDF is password-protected. Please remove the password and upload again." | Reject with `400` or fail extraction safely with clear guidance. | `FR-DOC-001` |
| **ERR-005** | Scanned PDF (No Extractable Text) | Extraction Service (`FR-DOC-002`) | "No selectable text found. Running OCR fallback; please review extracted text carefully." | Trigger OCR fallback; flag extracted pages with OCR uncertainty notice. | `FR-DOC-002` |
| **ERR-006** | Poor-Quality OCR | Extraction / Review | "OCR confidence is low on pages [X]. Verify extracted requirements against the original PDF." | Persist available text with low-confidence/review flag; allow manual edit. | `FR-DOC-002`, `FR-AI-004` |
| **ERR-007** | Complex Tables / Multi-Column Layout | Extraction / AI | "Complex layout detected. Review extracted requirements against source page [X]." | Preserve page boundaries; flag uncertain items for human review. | `FR-AI-002`, `FR-AI-004` |
| **ERR-008** | Missing Deadline in Tender | AI Extraction (`FR-AI-002`) | "Submission deadline not found in document. Please enter or verify manually." | Record deadline as `Unknown / Not Found`; never fabricate a date. | `FR-DLN-001`, `TC-06` |
| **ERR-009** | Ambiguous Requirements | AI Extraction | Marked `Ambiguous` / `Needs Review` with source quote. | Allow Tender Officer/Reviewer to edit, clarify, or confirm (`FR-AI-004`). | `FR-AI-004` |
| **ERR-010** | Conflicting Requirements | AI Extraction | Flagged with both source quotes and page references. | Present conflict note for human resolution; do not silently pick one. | `FR-AI-002`, `FR-AI-004` |
| **ERR-011** | AI Provider Timeout | AI Service (`FR-AI-001`) | "Analysis timed out. Your uploaded PDF is safe—click Retry Analysis." | Transition job to `Failed`; preserve uploaded PDF; allow retry. | `FR-AI-001`, `BR-011` |
| **ERR-012** | AI Provider Rate Limit (429) | AI Service | "AI service is temporarily busy. Please retry in a few moments." | Bounded exponential backoff; if exhausted, mark `Failed` with retry. | `FR-AI-001`, `BR-011` |
| **ERR-013** | Malformed AI JSON Response | Schema Validator (`FR-AI-002`) | "AI output could not be validated. Please retry analysis." | Reject invalid payload; retry once if configured, else mark `Failed`. | `FR-AI-002`, `TC-11` |
| **ERR-014** | Unauthorized / Cross-Company Access | AuthZ Middleware (`FR-AUTH-006`) | "You do not have permission to access this resource." | Return `403` (or `404`); log security event without leaking data. | `FR-AUTH-006`, `TC-10` |
| **ERR-015** | Missing Company Evidence | Matching Service (`FR-MATCH-001`) | "No supporting company evidence found (`Gap Identified`). Upload or link evidence." | Mark requirement `Gap Identified`; provide link to Evidence Library. | `FR-MATCH-001` |
| **ERR-016** | No Relevant RAG Source for Q&A | Retrieval / Q&A (`FR-QA-001`) | "The available tender text does not provide enough information to answer this question." | Return explicit refusal without hallucinating (`TC-08`). | `FR-QA-001`, `TC-08` |
| **ERR-017** | Failed Report Generation / Export | Report Service (`FR-REP-001`) | "Unable to generate report right now. Your tender data is intact—please try again." | Log internal error with request ID; return `500` safe message. | `FR-REP-001`, `FR-REP-002` |
