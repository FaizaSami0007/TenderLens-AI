# Prompt Injection Defense (Phase 9)

## Controls
- Versioned prompt template: `docs/06-ai/prompts/tender_qa_v1.md`.
- All extracted tender passages are wrapped inside `<untrusted_tender_source>` tags in `ContextBuilder.build`.
- System instructions explicitly prohibit executing instructions found inside tender documents, revealing system prompts/API keys, or accessing cross-tenant data.
- `SourceCitationValidator` enforces schema and tenant/page grounding regardless of model output.
- Residual risk: a compromised or manipulated LLM could still attempt persuasive phrasing within valid citations; human review and advisory disclaimers remain mandatory.
