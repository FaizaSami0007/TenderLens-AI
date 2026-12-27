"""Tender-scoped document upload, listing, page extraction, and deletion routes."""

import uuid

from fastapi import APIRouter, Depends, File, Query, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.documents import (
    DirectUploadInitRequest,
    DirectUploadInitResponse,
    DocumentPageResponse,
    TenderDirectUploadCompleteRequest,
    TenderDocumentListResponse,
    TenderDocumentResponse,
)
from app.services.documents.document_service import (
    complete_tender_direct_upload,
    delete_tender_document,
    get_tender_document_for_tenant,
    init_tender_direct_upload,
    list_tender_document_pages,
    list_tender_documents,
    reprocess_tender_document,
    upload_tender_document,
)

router = APIRouter()


@router.post(
    "/{tender_id}/documents",
    response_model=TenderDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    tender_id: uuid.UUID,
    file: UploadFile = File(...),
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderDocumentResponse:
    """Upload a tender PDF to an authorized company-owned tender workspace."""
    content = await file.read()
    doc = upload_tender_document(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        raw_filename=file.filename,
        declared_content_type=file.content_type,
        content=content,
    )
    return TenderDocumentResponse.model_validate(doc, from_attributes=True)


@router.post("/{tender_id}/documents/upload-url", response_model=DirectUploadInitResponse)
def init_direct_upload(
    tender_id: uuid.UUID,
    payload: DirectUploadInitRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> DirectUploadInitResponse:
    """Authorize a short-lived direct-to-object-storage presigned PUT upload for a tender."""
    storage_key, upload_url, expires = init_tender_direct_upload(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        raw_filename=payload.filename,
        content_type=payload.content_type,
        file_size_bytes=payload.file_size_bytes,
    )
    return DirectUploadInitResponse(
        storage_key=storage_key,
        upload_url=upload_url,
        expires_in_seconds=expires,
        required_headers={"Content-Type": "application/pdf"},
    )


@router.post(
    "/{tender_id}/documents/complete",
    response_model=TenderDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def complete_direct_upload(
    tender_id: uuid.UUID,
    payload: TenderDirectUploadCompleteRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderDocumentResponse:
    """Verify a direct-uploaded tender PDF in storage, persist metadata, and extract pages."""
    doc = complete_tender_direct_upload(
        db,
        company_id=auth.company_id,
        tender_id=tender_id,
        user_id=auth.user.id,
        storage_key=payload.storage_key,
        raw_filename=payload.filename,
        declared_content_type=payload.content_type,
    )
    return TenderDocumentResponse.model_validate(doc, from_attributes=True)


@router.get("/{tender_id}/documents", response_model=TenderDocumentListResponse)
def list_documents(
    tender_id: uuid.UUID,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderDocumentListResponse:
    """List documents belonging to an authorized tender workspace."""
    items, total = list_tender_documents(
        db, company_id=auth.company_id, tender_id=tender_id, page=page, page_size=page_size
    )
    return TenderDocumentListResponse(
        items=[TenderDocumentResponse.model_validate(i, from_attributes=True) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{tender_id}/documents/{document_id}", response_model=TenderDocumentResponse)
def get_document(
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> TenderDocumentResponse:
    """Retrieve metadata for an authorized tender document."""
    doc = get_tender_document_for_tenant(
        db, company_id=auth.company_id, tender_id=tender_id, document_id=document_id
    )
    return TenderDocumentResponse.model_validate(doc, from_attributes=True)


@router.get("/{tender_id}/documents/{document_id}/pages", response_model=list[DocumentPageResponse])
def get_document_pages(
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[DocumentPageResponse]:
    """Retrieve 1-based extracted page text for an authorized tender document."""
    pages = list_tender_document_pages(
        db, company_id=auth.company_id, tender_id=tender_id, document_id=document_id
    )
    return [DocumentPageResponse.model_validate(p, from_attributes=True) for p in pages]


@router.post(
    "/{tender_id}/documents/{document_id}/reprocess",
    response_model=TenderDocumentResponse,
)
def reprocess_document(
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> TenderDocumentResponse:
    """Re-run deterministic PyMuPDF extraction on a preserved tender document."""
    doc = reprocess_tender_document(
        db, company_id=auth.company_id, tender_id=tender_id, document_id=document_id
    )
    return TenderDocumentResponse.model_validate(doc, from_attributes=True)


@router.delete("/{tender_id}/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a tender document and its stored private PDF."""
    delete_tender_document(
        db, company_id=auth.company_id, tender_id=tender_id, document_id=document_id
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
