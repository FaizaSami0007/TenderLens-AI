"""Context assembly, source citation validation, provider boundary, and Q&A orchestration."""

import re
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.document_page import DocumentPage
from app.models.tender_conversation import TenderConversation
from app.models.tender_document import TenderDocument
from app.models.tender_message import TenderMessage
from app.services.rag.retrieval import RetrievalResult, RetrievalService
from app.services.tenders.tender_service import get_tender_for_tenant

PROMPT_VERSION = "tender_qa_v1"
MAX_CONTEXT_CHARS = 12000
MAX_QUESTION_CHARS = 1000
ADVISORY_NOTICE = (
    "Advisory decision-support only. Grounded in extracted tender text; does not constitute "
    "legal advice, official eligibility, or guaranteed compliance."
)


@dataclass(frozen=True)
class ValidatedCitation:
    """Server-validated source citation bound to an authorized tender document & page."""

    source_document_id: str
    filename: str
    page_no: int
    supporting_excerpt: str
    section_heading: str | None = None


@dataclass(frozen=True)
class ProviderAnswerOutput:
    """Structured answer returned by an AIAnswerProvider before citation validation."""

    answer: str
    uncertainty_state: str
    citations: list[dict]
    limitations: list[str]
    suggested_followups: list[str]
    provider_name: str
    model_id: str


class AIAnswerProvider(ABC):
    """Abstract provider boundary for tender Q&A generation (ADR-007)."""

    provider_name: str
    model_id: str

    @abstractmethod
    def generate_answer(
        self,
        *,
        question: str,
        bounded_context: str,
        retrieval: RetrievalResult,
        prompt_version: str,
    ) -> ProviderAnswerOutput:
        """Generate a structured answer strictly from `bounded_context`."""


class UnconfiguredAIAnswerProvider(AIAnswerProvider):
    """Safe default when ADR-007 is Proposed or GEMINI_API_KEY is unset."""

    provider_name = "unconfigured"
    model_id = "none"

    def generate_answer(
        self,
        *,
        question: str,
        bounded_context: str,
        retrieval: RetrievalResult,
        prompt_version: str,
    ) -> ProviderAnswerOutput:
        citations = [
            {
                "source_document_id": str(p.tender_document_id),
                "filename": p.filename,
                "page_no": p.page_no,
                "supporting_excerpt": p.content[:320],
                "section_heading": p.section_ref,
            }
            for p in retrieval.passages[:5]
        ]
        limitations = [
            "Live AI answer generation is unavailable: ADR-007 (Gemini model selection) "
            "requires owner approval and server-side GEMINI_API_KEY configuration.",
            "Showing deterministic lexical retrieval passages from your authorized tender "
            "documents for human inspection.",
        ]
        if retrieval.ocr_required_page_count > 0:
            limitations.append(
                f"{retrieval.ocr_required_page_count} page(s) require OCR and were not searched."
            )

        if citations:
            answer = (
                "AI answer generation is currently unavailable (ADR-007 awaiting approval), "
                f"but {len(citations)} matching source passage(s) were retrieved from your "
                "tender documents below for review."
            )
        else:
            answer = (
                "AI answer generation is currently unavailable (ADR-007 awaiting approval), "
                "and no matching lexical passages were found for your question."
            )

        return ProviderAnswerOutput(
            answer=answer,
            uncertainty_state="provider_unavailable",
            citations=citations,
            limitations=limitations,
            suggested_followups=[],
            provider_name=self.provider_name,
            model_id=self.model_id,
        )


def get_qa_provider() -> AIAnswerProvider:
    """FastAPI dependency returning the active AIAnswerProvider."""
    return UnconfiguredAIAnswerProvider()


class ContextBuilder:
    """Builds a bounded, untrusted-data-delimited prompt context from retrieval results."""

    @staticmethod
    def build(retrieval: RetrievalResult, *, max_chars: int = MAX_CONTEXT_CHARS) -> str:
        parts: list[str] = []
        used = 0

        for idx, p in enumerate(retrieval.passages, start=1):
            block = (
                f"[PASSAGE {idx}] doc_id={p.tender_document_id} filename={p.filename} "
                f"page={p.page_no} section={p.section_ref or 'N/A'}\n"
                f"<untrusted_tender_source>\n{p.content}\n</untrusted_tender_source>\n"
            )
            if used + len(block) > max_chars:
                break
            parts.append(block)
            used += len(block)

        if retrieval.requirements and used < max_chars:
            req_lines = ["<extracted_requirements>"]
            for r in retrieval.requirements:
                line = (
                    f"- [{r.category}] (page {r.page_no or 'N/A'}, {r.review_status}): "
                    f"{r.requirement_text}"
                )
                req_lines.append(line)
            req_lines.append("</extracted_requirements>")
            req_block = "\n".join(req_lines)
            if used + len(req_block) <= max_chars:
                parts.append(req_block)

        return "\n".join(parts)


class SourceCitationValidator:
    """Validates every citation server-side against authorized tenant documents & pages."""

    @staticmethod
    def validate_citations(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        raw_citations: list[dict],
    ) -> list[ValidatedCitation]:
        valid: list[ValidatedCitation] = []
        docs = {
            str(d.id): d
            for d in db.scalars(
                select(TenderDocument).where(
                    TenderDocument.tender_id == tender_id,
                    TenderDocument.company_id == company_id,
                    TenderDocument.processing_status != "deleted",
                )
            )
        }

        for item in raw_citations:
            doc_id = str(item.get("source_document_id", "")).strip()
            doc = docs.get(doc_id)
            if doc is None:
                continue

            try:
                page_no = int(item.get("page_no", 0))
            except (TypeError, ValueError):
                continue
            if page_no < 1:
                continue

            page = db.scalar(
                select(DocumentPage).where(
                    DocumentPage.tender_document_id == doc.id,
                    DocumentPage.page_no == page_no,
                    DocumentPage.extraction_status == "extracted",
                )
            )
            if page is None:
                continue

            excerpt = str(item.get("supporting_excerpt", "")).strip()
            if not excerpt:
                continue

            # Grounding check: excerpt must appear in page text (normalized) or share >=60% tokens
            norm_page = re.sub(r"\s+", " ", page.raw_text).lower()
            norm_excerpt = re.sub(r"\s+", " ", excerpt).lower()
            if norm_excerpt[:80] not in norm_page:
                excerpt_tokens = set(re.findall(r"[a-z0-9]{3,}", norm_excerpt))
                page_tokens = set(re.findall(r"[a-z0-9]{3,}", norm_page))
                if not excerpt_tokens:
                    continue
                overlap = len(excerpt_tokens & page_tokens) / len(excerpt_tokens)
                if overlap < 0.6:
                    continue

            section_heading = item.get("section_heading")
            valid.append(
                ValidatedCitation(
                    source_document_id=doc_id,
                    filename=doc.filename,
                    page_no=page_no,
                    supporting_excerpt=excerpt[:400],
                    section_heading=str(section_heading)[:150] if section_heading else None,
                )
            )
        return valid


class ConversationService:
    """Manages user- and tender-scoped Q&A conversations."""

    @staticmethod
    def create_conversation(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        user_id: uuid.UUID,
        title: str | None = None,
    ) -> TenderConversation:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        conv = TenderConversation(
            company_id=company_id,
            tender_id=tender_id,
            user_id=user_id,
            title=(title.strip() if title and title.strip() else "New Tender Q&A")[:200],
        )
        db.add(conv)
        db.commit()
        db.refresh(conv)
        return conv

    @staticmethod
    def list_conversations(
        db: Session,
        *,
        company_id: uuid.UUID,
        tender_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> list[TenderConversation]:
        get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
        return list(
            db.scalars(
                select(TenderConversation)
                .where(
                    TenderConversation.company_id == company_id,
                    TenderConversation.tender_id == tender_id,
                    TenderConversation.user_id == user_id,
                    TenderConversation.is_archived.is_(False),
                )
                .order_by(TenderConversation.updated_at.desc())
            )
        )

    @staticmethod
    def get_authorized_conversation(
        db: Session,
        *,
        company_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> TenderConversation:
        conv = db.scalar(
            select(TenderConversation).where(
                TenderConversation.id == conversation_id,
                TenderConversation.company_id == company_id,
                TenderConversation.user_id == user_id,
                TenderConversation.is_archived.is_(False),
            )
        )
        if conv is None:
            raise AppError(
                status_code=status.HTTP_404_NOT_FOUND,
                code="CONVERSATION_NOT_FOUND",
                message="Conversation not found.",
            )
        return conv

    @staticmethod
    def list_messages(
        db: Session,
        *,
        company_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> tuple[TenderConversation, list[TenderMessage]]:
        conv = ConversationService.get_authorized_conversation(
            db, company_id=company_id, conversation_id=conversation_id, user_id=user_id
        )
        msgs = list(
            db.scalars(
                select(TenderMessage)
                .where(
                    TenderMessage.conversation_id == conv.id,
                    TenderMessage.company_id == company_id,
                )
                .order_by(TenderMessage.created_at.asc())
            )
        )
        return conv, msgs

    @staticmethod
    def archive_conversation(
        db: Session,
        *,
        company_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        conv = ConversationService.get_authorized_conversation(
            db, company_id=company_id, conversation_id=conversation_id, user_id=user_id
        )
        conv.is_archived = True
        db.commit()


class TenderAssistantService:
    """Orchestrates retrieval, provider invocation, citation validation, and persistence."""

    @staticmethod
    def ask_question(
        db: Session,
        *,
        company_id: uuid.UUID,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        question: str,
        provider: AIAnswerProvider,
    ) -> tuple[TenderMessage, TenderMessage]:
        clean_q = question.strip()
        if not clean_q:
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="EMPTY_QUESTION",
                message="Question cannot be empty.",
            )
        if len(clean_q) > MAX_QUESTION_CHARS:
            raise AppError(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                code="QUESTION_TOO_LONG",
                message=f"Question exceeds {MAX_QUESTION_CHARS} characters.",
            )

        conv = ConversationService.get_authorized_conversation(
            db, company_id=company_id, conversation_id=conversation_id, user_id=user_id
        )
        get_tender_for_tenant(db, company_id=company_id, tender_id=conv.tender_id)

        retrieval = RetrievalService.retrieve(
            db,
            company_id=company_id,
            tender_id=conv.tender_id,
            question=clean_q,
        )

        limitations: list[str] = []
        if retrieval.ocr_required_page_count > 0:
            limitations.append(
                f"{retrieval.ocr_required_page_count} page(s) require OCR and were excluded "
                "from searchable extracted text."
            )

        if retrieval.extracted_page_count == 0:
            uncertainty = "insufficient_extraction"
            answer_text = (
                "No extracted tender text is available yet for this tender. Upload a tender "
                "PDF with readable text before asking questions."
            )
            validated_citations: list[ValidatedCitation] = []
            provider_name = "retrieval"
            model_id = "none"
        elif not retrieval.passages and not retrieval.requirements:
            uncertainty = "not_found"
            answer_text = (
                "The available extracted tender documents do not contain passages matching "
                "your question."
            )
            validated_citations = []
            provider_name = "retrieval"
            model_id = "none"
        else:
            bounded_ctx = ContextBuilder.build(retrieval)
            try:
                out = provider.generate_answer(
                    question=clean_q,
                    bounded_context=bounded_ctx,
                    retrieval=retrieval,
                    prompt_version=PROMPT_VERSION,
                )
            except Exception as exc:
                raise AppError(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    code="ASSISTANT_PROVIDER_ERROR",
                    message="Tender Assistant provider failed safely; your question was not saved.",
                ) from exc

            validated_citations = SourceCitationValidator.validate_citations(
                db,
                company_id=company_id,
                tender_id=conv.tender_id,
                raw_citations=out.citations,
            )
            uncertainty = out.uncertainty_state
            answer_text = out.answer
            limitations = list(dict.fromkeys(out.limitations + limitations))
            provider_name = out.provider_name
            model_id = out.model_id

            if uncertainty in {"supported", "partially_supported"} and not validated_citations:
                uncertainty = "not_found"
                answer_text = (
                    "The generated answer lacked verifiable source citations in the authorized "
                    "tender documents, so it was withheld."
                )

        if conv.title == "New Tender Q&A":
            conv.title = clean_q[:80]

        user_msg = TenderMessage(
            conversation_id=conv.id,
            company_id=company_id,
            tender_id=conv.tender_id,
            role="user",
            content=clean_q,
        )
        assistant_msg = TenderMessage(
            conversation_id=conv.id,
            company_id=company_id,
            tender_id=conv.tender_id,
            role="assistant",
            content=answer_text,
            uncertainty_state=uncertainty,
            citations_json=[
                {
                    "source_document_id": c.source_document_id,
                    "filename": c.filename,
                    "page_no": c.page_no,
                    "supporting_excerpt": c.supporting_excerpt,
                    "section_heading": c.section_heading,
                }
                for c in validated_citations
            ],
            limitations_json=limitations,
            provider_name=provider_name,
            model_id=model_id,
            prompt_version=PROMPT_VERSION,
        )
        conv.updated_at = datetime.now(UTC)
        db.add(user_msg)
        db.add(assistant_msg)
        db.commit()
        db.refresh(user_msg)
        db.refresh(assistant_msg)
        return user_msg, assistant_msg
