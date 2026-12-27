"""Company evidence document upload, listing, page extraction, and deletion routes."""

import uuid
from datetime import date

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import AuthContext, get_current_auth, require_roles
from app.db.session import get_db
from app.schemas.compliance import CompanyDocumentValidityUpdate
from app.schemas.documents import (
    CompanyDirectUploadCompleteRequest,
    CompanyDocumentListResponse,
    CompanyDocumentResponse,
    DirectUploadInitRequest,
    DirectUploadInitResponse,
    DocumentPageResponse,
)
from app.services.documents.document_service import (
    complete_company_direct_upload,
    delete_company_document,
    get_company_document_for_tenant,
    init_company_direct_upload,
    list_company_document_pages,
    list_company_documents,
    reprocess_company_document,
    upload_company_document,
)
from app.services.matching.compliance_service import update_company_document_validity

router = APIRouter()


@router.post("", response_model=CompanyDocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(default="Certificate"),
    issue_date: date | None = Form(default=None),
    expiry_date: date | None = Form(default=None),
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> CompanyDocumentResponse:
    """Upload a company evidence PDF, store privately, and extract page-level text."""
    content = await file.read()
    doc = upload_company_document(
        db,
        company_id=auth.company_id,
        user_id=auth.user.id,
        raw_filename=file.filename,
        declared_content_type=file.content_type,
        content=content,
        document_type=document_type,
        issue_date=issue_date,
        expiry_date=expiry_date,
    )
    return CompanyDocumentResponse.model_validate(doc, from_attributes=True)


@router.post("/upload-url", response_model=DirectUploadInitResponse)
def init_direct_upload(
    payload: DirectUploadInitRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> DirectUploadInitResponse:
    """Authorize a short-lived direct-to-object-storage presigned PUT upload."""
    storage_key, upload_url, expires = init_company_direct_upload(
        db,
        company_id=auth.company_id,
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
    "/complete",
    response_model=CompanyDocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def complete_direct_upload(
    payload: CompanyDirectUploadCompleteRequest,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> CompanyDocumentResponse:
    """Verify a direct-uploaded company PDF in storage, persist metadata, and extract pages."""
    doc = complete_company_direct_upload(
        db,
        company_id=auth.company_id,
        user_id=auth.user.id,
        storage_key=payload.storage_key,
        raw_filename=payload.filename,
        declared_content_type=payload.content_type,
        document_type=payload.document_type,
        issue_date=payload.issue_date,
        expiry_date=payload.expiry_date,
    )
    return CompanyDocumentResponse.model_validate(doc, from_attributes=True)


@router.get("", response_model=CompanyDocumentListResponse)
def list_documents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> CompanyDocumentListResponse:
    """List company documents scoped strictly to the authenticated user's company."""
    items, total = list_company_documents(
        db, company_id=auth.company_id, page=page, page_size=page_size
    )
    return CompanyDocumentListResponse(
        items=[CompanyDocumentResponse.model_validate(i, from_attributes=True) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{document_id}", response_model=CompanyDocumentResponse)
def get_document(
    document_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> CompanyDocumentResponse:
    """Retrieve metadata for a company-owned document."""
    doc = get_company_document_for_tenant(
        db, company_id=auth.company_id, document_id=document_id
    )
    return CompanyDocumentResponse.model_validate(doc, from_attributes=True)


@router.get("/{document_id}/pages", response_model=list[DocumentPageResponse])
def get_document_pages(
    document_id: uuid.UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_db),
) -> list[DocumentPageResponse]:
    """Retrieve page-level extracted text preserving original 1-based page numbers."""
    pages = list_company_document_pages(
        db, company_id=auth.company_id, document_id=document_id
    )
    return [DocumentPageResponse.model_validate(p, from_attributes=True) for p in pages]


@router.post("/{document_id}/reprocess", response_model=CompanyDocumentResponse)
def reprocess_document(
    document_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> CompanyDocumentResponse:
    """Re-run deterministic PyMuPDF extraction on a preserved company document."""
    doc = reprocess_company_document(
        db, company_id=auth.company_id, document_id=document_id
    )
    return CompanyDocumentResponse.model_validate(doc, from_attributes=True)


@router.patch("/{document_id}/validity", response_model=CompanyDocumentResponse)
def update_document_validity(
    document_id: uuid.UUID,
    payload: CompanyDocumentValidityUpdate,
    auth: AuthContext = Depends(
        require_roles("Company Admin", "Tender Officer", "Reviewer")
    ),
    db: Session = Depends(get_db),
) -> CompanyDocumentResponse:
    """Update issue/expiry/authority metadata and distinguish user-supplied vs verified dates."""
    doc = update_company_document_validity(
        db,
        company_id=auth.company_id,
        document_id=document_id,
        reviewer_id=auth.user.id,
        payload=payload,
    )
    return CompanyDocumentResponse.model_validate(doc, from_attributes=True)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: uuid.UUID,
    auth: AuthContext = Depends(require_roles("Company Admin", "Tender Officer")),
    db: Session = Depends(get_db),
) -> Response:
    """Delete a company document and its stored private PDF."""
    delete_company_document(db, company_id=auth.company_id, document_id=document_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
