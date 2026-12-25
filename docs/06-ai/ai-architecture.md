# AI Architecture (`Phase 7`)

- **Adapter Boundary (`backend/app/services/ai/provider.py`):** Defines `AIProviderAdapter` (`provider_name`, `model_id`, `extract_requirements(...)`). Production defaults to `UnconfiguredAIProvider` until `ADR-007` is approved.
- **Orchestration (`analysis_service.py`):** Sends only bounded `extracted` pages of the authorized tender, enforces `validate_extraction_output`, persists `TenderRequirement` + `AnalysisJob` + `AIAnalysisHistory`.
- **No Unapproved Services:** No external OCR, vector DB, Redis, or unapproved LLM provider is invoked.
