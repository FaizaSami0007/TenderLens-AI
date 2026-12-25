# 07 — Test Plan

## 1. Test levels
- Unit tests: parsing helpers, validators, status transitions and service functions.
- Integration tests: API, database, file storage and AI adapter boundaries.
- End-to-end tests: complete user workflows.
- AI evaluation: extraction, grounding, classification and refusal to invent.
- Usability tests: task completion and interface clarity.
- Security checks: authentication, authorization, upload validation and secret handling.

## 2. Starter test cases
| ID | Scenario | Expected result |
|---|---|---|
| TC-01 | Upload valid text-based PDF | File accepted and processing job created |
| TC-02 | Upload non-PDF file | Clear validation error |
| TC-03 | Upload oversized PDF | Rejected with size guidance |
| TC-04 | Upload corrupt PDF | Safe failure status; no crash |
| TC-05 | Analyze tender with stated deadline | Deadline extracted with source reference |
| TC-06 | Tender contains no deadline | Deadline marked unknown/not found |
| TC-07 | Ask question answered in source | Answer includes relevant citation |
| TC-08 | Ask unsupported question | System says source does not provide answer |
| TC-09 | Match requirement to unreviewed evidence | Needs Verification, not Matched |
| TC-10 | Access another company's tender | Access denied |
| TC-11 | AI returns malformed JSON | Validation failure/retry path; no invalid record |
| TC-12 | Generate proposal with missing company fact | Placeholder inserted; no fabricated claim |

## 3. Test document corpus
Prepare authorized or synthetic samples:
- Clean text PDF with simple headings.
- PDF with complex tables.
- Scanned PDF requiring OCR.
- Multi-column PDF.
- Incomplete/ambiguous tender.
- Tender with conflicting dates or requirements.

## 4. AI evaluation record
For each sample, record expected facts, observed extraction, source-reference correctness, unsupported claims, reviewer corrections, prompt/model version and pass/fail.

## 5. Release criteria
No unresolved critical security issue; all Must requirements pass; core workflow has no blocker; AI uncertainty is visible; deployment and documentation are verified.
