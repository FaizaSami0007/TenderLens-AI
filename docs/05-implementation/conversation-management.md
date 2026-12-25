# Phase 9: Tender Conversation Management

## Schema (`0006_phase9_assistant`)
- **`tender_conversations`:** `id`, `company_id`, `tender_id`, `user_id`, `title`, `is_archived`, `created_at`, `updated_at`.
- **`tender_messages`:** `id`, `conversation_id`, `company_id`, `tender_id`, `role` (`user` / `assistant`), `content`, `uncertainty_state`, `citations_json`, `limitations_json`, `provider_name`, `model_id`, `prompt_version`, `created_at`.

## Authorization Rules
Every conversation endpoint verifies `(company_id, user_id)` ownership and `is_archived = false`. Users cannot access another user's or another company's conversations (`404`). Provider errors return `503` before persisting messages so retries never create duplicate user messages.
