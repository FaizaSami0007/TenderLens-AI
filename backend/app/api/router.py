"""API v1 router registration."""

from fastapi import APIRouter

from app.api.routes import (
    analysis,
    assistant,
    auth,
    companies,
    company_documents,
    compliance,
    health,
    proposals,
    requirements,
    tender_documents,
    tenders,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(companies.router, prefix="/company", tags=["Company"])
api_router.include_router(
    company_documents.router, prefix="/company/documents", tags=["Company Documents"]
)
api_router.include_router(tenders.router, prefix="/tenders", tags=["Tenders"])
api_router.include_router(
    tender_documents.router, prefix="/tenders", tags=["Tender Documents"]
)
api_router.include_router(analysis.router, prefix="/tenders", tags=["AI Analysis"])
api_router.include_router(requirements.router, tags=["Requirements"])
api_router.include_router(compliance.router, tags=["Compliance"])
api_router.include_router(assistant.router, tags=["Tender Assistant"])
api_router.include_router(proposals.router, tags=["Proposal Workspace"])
