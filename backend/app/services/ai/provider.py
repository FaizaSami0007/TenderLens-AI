"""Provider-independent AI interface and unapproved-provider guard (ADR-007)."""

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass

from fastapi import status


@dataclass(frozen=True)
class PageInput:
    """Bounded, untrusted page text passed to an AI provider."""

    document_id: uuid.UUID
    page_no: int
    raw_text: str


@dataclass(frozen=True)
class AIProviderResult:
    """Raw structured response and token accounting from an AI provider."""

    raw_payload: dict
    input_tokens: int | None = None
    output_tokens: int | None = None


class AIProviderError(Exception):
    """Controlled error raised by AI providers (timeout, rate limit, malformed, unconfigured)."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int = status.HTTP_502_BAD_GATEWAY,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class AIProviderAdapter(ABC):
    """Abstract AI provider adapter for structured requirement extraction."""

    provider_name: str
    model_id: str

    @abstractmethod
    def extract_requirements(
        self,
        *,
        tender_title: str,
        authority: str,
        jurisdiction: str,
        pages: list[PageInput],
        prompt_version: str,
    ) -> AIProviderResult:
        """Return raw structured JSON matching AIExtractionOutput."""


class UnconfiguredAIProvider(AIProviderAdapter):
    """Safe default when ADR-007 is still Proposed or GEMINI_API_KEY is unset."""

    provider_name = "unconfigured"
    model_id = "none"

    def extract_requirements(
        self,
        *,
        tender_title: str,
        authority: str,
        jurisdiction: str,
        pages: list[PageInput],
        prompt_version: str,
    ) -> AIProviderResult:
        raise AIProviderError(
            code="AI_PROVIDER_NOT_APPROVED",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            message=(
                "Live AI extraction is paused: ADR-007 (Gemini model selection) requires owner "
                "approval and server-side GEMINI_API_KEY configuration."
            ),
        )


def get_ai_provider() -> AIProviderAdapter:
    """FastAPI dependency returning the active AIProviderAdapter."""
    return UnconfiguredAIProvider()
