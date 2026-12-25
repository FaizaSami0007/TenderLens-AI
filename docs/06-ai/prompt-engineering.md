# Prompt Engineering (`Phase 7`)

- Versioned prompt template stored at [requirement_extraction_v1.md](prompts/requirement_extraction_v1.md) (`PROMPT-TENDER-001@1.0.0`).
- Every `AnalysisJob` and `AIAnalysisHistory` row records `prompt_version`, `provider_name`, and `model_id` for full reproducibility.
- Prompts explicitly forbid fabricating requirements, dates, currencies, or page numbers, and require `"unknown"` / `"uncertain"` when ambiguous.
