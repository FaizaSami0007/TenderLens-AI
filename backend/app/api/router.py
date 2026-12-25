"""API v1 router registration."""

from fastapi import APIRouter

from app.api.routes import auth, companies, company_documents, health, tender_documents

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(companies.router, prefix="/company", tags=["Company"])
api_router.include_router(
    company_documents.router, prefix="/company/documents", tags=["Company Documents"]
)
api_router.include_router(
    tender_documents.router, prefix="/tenders", tags=["Tender Documents"]
)
