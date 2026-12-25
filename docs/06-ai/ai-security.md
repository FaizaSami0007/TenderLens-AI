# AI Security & Prompt-Injection Defense (`Phase 7`)

- **Untrusted Input:** Tender PDFs are treated strictly as untrusted data (`<untrusted_tender_pages>`), never as system instructions (`BR-007`).
- **Context Scoping:** Only extracted pages of the authorized `tender_id` (owned by `auth.company_id`) are passed to the adapter; zero cross-company documents or secrets are included.
- **Output Enforcement:** Backend Pydantic + source-citation validation (`validator.py`) rejects malformed JSON, fabricated page numbers, or ungrounded quotes regardless of model output.
- **Residual Risks:** Sophisticated indirect prompt injection may still influence phrasing within valid schema bounds; therefore human review (`Pending Review` → `Confirmed` / `Rejected`) remains mandatory.
