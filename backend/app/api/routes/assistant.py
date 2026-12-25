"""Phase 9 Tender Assistant & Retrieval-Augmented Q&A API routes."""

import uuid

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth
from app.db.session import get_db
from app.schemas.assistant import (
    AskQuestionRequest,
    AskQuestionResponse,
    ConversationCreateRequest,
    ConversationDetailResponse,
    ConversationResponse,
    MessageResponse,
    RetrievedPassageItem,
    RetrievedRequirementItem,
    TenderRetrievalResponse,
)
from app.services.rag.qa_service import (
    ADVISORY_NOTICE,
    AIAnswerProvider,
    ConversationService,
    TenderAssistantService,
    get_qa_provider,
)
from app.services.rag.retrieval import RetrievalService
from app.services.tenders.tender_service import get_tender_for_tenant

router = APIRouter()


@router.get(
    "/tenders/{tender_id}/conversations",
    response_model=list[ConversationResponse],
)
def list_conversations(
    tender_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[ConversationResponse]:
    """List the authenticated user's conversations for an authorized tender."""
    convs = ConversationService.list_conversations(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
    )
    return [ConversationResponse.model_validate(c, from_attributes=True) for c in convs]


@router.post(
    "/tenders/{tender_id}/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(
    tender_id: uuid.UUID,
    payload: ConversationCreateRequest,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ConversationResponse:
    """Create a new user- and tender-scoped Q&A conversation."""
    conv = ConversationService.create_conversation(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        title=payload.title,
    )
    return ConversationResponse.model_validate(conv, from_attributes=True)


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailResponse,
)
def get_conversation(
    conversation_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> ConversationDetailResponse:
    """Retrieve conversation metadata and ordered message history."""
    conv, msgs = ConversationService.list_messages(
        db,
        company_id=auth.company_id,
        conversation_id=conversation_id,
        user_id=auth.user.id,
    )
    return ConversationDetailResponse(
        conversation=ConversationResponse.model_validate(conv, from_attributes=True),
        messages=[MessageResponse.model_validate(m, from_attributes=True) for m in msgs],
    )


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def archive_conversation(
    conversation_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> Response:
    """Archive a user-owned conversation."""
    ConversationService.archive_conversation(
        db,
        company_id=auth.company_id,
        conversation_id=conversation_id,
        user_id=auth.user.id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=AskQuestionResponse,
    status_code=status.HTTP_201_CREATED,
)
def ask_question(
    conversation_id: uuid.UUID,
    payload: AskQuestionRequest,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
    provider: AIAnswerProvider = Depends(get_qa_provider),
) -> AskQuestionResponse:
    """Submit a question, retrieve tender passages, validate citations, and persist."""
    user_msg, assistant_msg = TenderAssistantService.ask_question(
        db,
        company_id=auth.company_id,
        conversation_id=conversation_id,
        user_id=auth.user.id,
        question=payload.question,
        provider=provider,
    )
    return AskQuestionResponse(
        user_message=MessageResponse.model_validate(user_msg, from_attributes=True),
        assistant_message=MessageResponse.model_validate(
            assistant_msg, from_attributes=True
        ),
        advisory_notice=ADVISORY_NOTICE,
    )


@router.get(
    "/tenders/{tender_id}/retrieve",
    response_model=TenderRetrievalResponse,
)
def retrieve_tender_passages(
    tender_id: uuid.UUID,
    q: str = Query(..., min_length=1, max_length=1000),
    limit: int = Query(default=8, ge=1, le=20),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderRetrievalResponse:
    """Retrieve lexical passages and matching requirements for an authorized tender."""
    get_tender_for_tenant(db, company_id=auth.company_id, tender_id=tender_id)
    res = RetrievalService.retrieve(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        question=q,
        limit=limit,
    )
    return TenderRetrievalResponse(
        tender_id=tender_id,
        normalized_query=res.normalized_query,
        extracted_page_count=res.extracted_page_count,
        ocr_required_page_count=res.ocr_required_page_count,
        passages=[
            RetrievedPassageItem(
                chunk_id=p.chunk_id,
                tender_document_id=p.tender_document_id,
                filename=p.filename,
                page_no=p.page_no,
                section_ref=p.section_ref,
                content=p.content,
            )
            for p in res.passages
        ],
        requirements=[
            RetrievedRequirementItem(
                requirement_id=r.requirement_id,
                category=r.category,
                requirement_text=r.requirement_text,
                page_no=r.page_no,
                source_document_id=r.source_document_id,
                source_quote=r.source_quote,
                review_status=r.review_status,
            )
            for r in res.requirements
        ],
    )
