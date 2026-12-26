# ADR-007: AI Provider Strategy — Deterministic-Only Initial Launch (`D-007`)

- **Status:** Accepted (Deterministic-Only Initial Launch; Live Gemini Deferred)
- **Date:** 2026-12-25 (Owner Decision Recorded: 2026-12-26)

## 1. Problem
Select the Gemini API SDK and default model for structured requirement extraction, compliance explanation, Q&A, and proposal drafting, based on current official Google Gemini documentation (`ai.google.dev`).

## 2. Verified Model Comparison (Official `ai.google.dev` Docs)
| Attribute | `gemini-2.5-flash` | `gemini-2.5-pro` |
|---|---|---|
| **SDK** | `google-genai` (`genai.Client()`, `types.GenerateContentConfig`) | `google-genai` |
| **Structured Output** | Native `response_mime_type="application/json"` + `response_schema=PydanticModel` (`response.parsed`) | Native `response_mime_type="application/json"` + `response_schema=PydanticModel` |
| **PDF / Multimodal** | Native PDF inline (`< 20 MB`) & Files API (`<= 50 MB`, 1,000 pages) | Native PDF inline & Files API |
| **Context Window** | `1,048,576` input tokens / `65,536` max output tokens | `1,048,576` input tokens / `65,536` max output tokens |
| **Standard Pricing** | `$0.30` / 1M input tokens; `$2.50` / 1M output tokens | `$1.25` / 1M input tokens; `$10.00` / 1M output tokens |
| **Latency & Cost Fit** | Low latency, ~4x cheaper — ideal default for MVP extraction & Q&A | Higher reasoning depth for complex/ambiguous fallback |

## 3. Approved Decision (`D-007`, 2026-12-26) & Consequences
- **Approved Initial Release Mode:** **Deterministic-only initial launch.** Live Gemini API calls are **not** enabled and `GEMINI_API_KEY` is **not** required or requested for deployment.
- **Retained Capabilities:** PyMuPDF page-aware extraction, PostgreSQL `tsvector` lexical retrieval, deterministic candidate evidence matching, `BR-004` human compliance review, and 13-section deterministic proposal drafting + `.docx` export.
- **Provider Abstraction:** `AIProviderAdapter` (`UnconfiguredAIProvider`) and `AIAnswerProvider` (`UnconfiguredAIAnswerProvider`) remain intact so future owner-approved LLM integration can be enabled without architectural rewrite, while clearly labeling AI generation as unavailable (`503` / `provider_unavailable`) in UI and API responses.
- **Future Model Candidate:** `gemini-2.5-flash` via `google-genai` remains the documented candidate if generative AI is later approved in a subsequent release.
