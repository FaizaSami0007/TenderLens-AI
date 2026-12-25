# Phase 9: Tender Assistant Implementation

## Overview
`TenderAssistantService` (`backend/app/services/rag/qa_service.py`) provides tender-scoped Q&A grounded in extracted tender documents and requirements.

## ADR-007 Governance Gate
`ADR-007` (`gemini-2.5-flash` via `google-genai`) remains **Proposed**. Accordingly:
- `UnconfiguredAIAnswerProvider` is active by default and returns `uncertainty_state = "provider_unavailable"` without faking generative AI text.
- Deterministic PostgreSQL lexical retrieval (`RetrievalService`) still executes and returns validated source passages (`filename`, `page_no`, `supporting_excerpt`) for human inspection.
- No assistant response ever alters `RequirementEvidence` or `ComplianceResult`.
