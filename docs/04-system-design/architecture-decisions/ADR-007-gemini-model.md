# ADR-007: Gemini Model Selection & SDK Configuration

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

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

## 3. Recommendation & Consequences
- **Default Model:** `gemini-2.5-flash` configured via `GEMINI_MODEL` environment variable (never hardcoded), using the official **`google-genai`** Python SDK with `temperature=0.0` and Pydantic `response_schema`.
- **Fallback/Override:** Keep `GEMINI_MODEL` configurable so `gemini-2.5-pro` can be selected for evaluation or complex tenders without code changes.
- **Human Approval:** Required at Milestone Gate `G3`.
