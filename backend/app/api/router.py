"""API v1 router registration."""

from fastapi import APIRouter

from app.api.routes import auth, companies, health

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(companies.router, prefix="/company", tags=["Company"])
