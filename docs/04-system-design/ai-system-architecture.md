# AI System Architecture (`ADR-006`, `ADR-007`)

## 1. AI vs Deterministic Responsibility Boundaries
| Deterministic Application Logic (No LLM) | AI-Assisted Logic (`google-genai` Adapter) |
|---|---|
| Authentication, RBAC, `company_id` isolation | Identifying candidate tender requirements & categories |
| File validation (`%PDF-`, size, SHA-256) | Extracting candidate deadlines, financial & eligibility terms |
| `analysis_jobs` state transitions & retries | Suggesting candidate evidence links (`Needs Verification` only) |
| Enforcing `Matched` requires human review (`BR-004`) | Answering tender questions from retrieved chunks (`FR-QA-001`) |
| Computing internal completeness `%` & disclaimers (`BR-010`) | Drafting editable proposal sections with `[MISSING: ...]` placeholders |

## 2. Backend AI Service Components
- **`GeminiProviderAdapter`:** Wraps `google-genai` (`genai.Client()`), reads `GEMINI_API_KEY` & `GEMINI_MODEL` (default `gemini-2.5-flash`) from server env, enforces `temperature=0.0` for extraction and `60s` timeout.
- **`PromptRegistry`:** Loads versioned prompts from `prompts/*.md` and binds `prompt_id` + `prompt_version` to every `ai_analysis_history` log.
- **`StructuredOutputValidator`:** Uses Pydantic v2 schemas (`response_schema`) to reject malformed JSON or out-of-range page numbers (`page_no > page_count`).
- **`TenderExtractionService`:** Processes `document_pages` in page-bounded batches (preserving `[Page N]` markers) into `TenderRequirement` candidates.
- **`RequirementMatchingService`:** Compares requirements with company profile/projects/documents; assigns `Gap Identified` when absent and `Needs Verification` when candidate/unreviewed/expired (`BR-004`, `BR-005`).
- **`ProposalGenerationService`:** Supplies verified company facts + reviewed requirements only, instructing Gemini to emit `[MISSING: ...]` for absent facts (`BR-008`).

## 3. Auditability (`ai_analysis_history`)
Every AI invocation records `tender_id`, `company_id`, `task_type`, `model_id`, `prompt_version`, `status`, `input_tokens`, `output_tokens`, and `error_message` (without logging confidential PDF content).
