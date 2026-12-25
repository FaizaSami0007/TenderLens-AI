"""Company-scoped profile management service."""

import uuid

from fastapi import status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.company import Company
from app.schemas.company import CompanyProfileUpdate


def get_company_for_tenant(db: Session, company_id: uuid.UUID) -> Company:
    """Fetch a company strictly scoped to the authorized tenant company_id."""
    company = db.scalar(select(Company).where(Company.id == company_id))
    if company is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="COMPANY_NOT_FOUND",
            message="Company workspace not found.",
        )
    return company


def update_company_for_tenant(
    db: Session, company_id: uuid.UUID, payload: CompanyProfileUpdate
) -> Company:
    """Update profile fields strictly for the authorized tenant company_id."""
    company = get_company_for_tenant(db, company_id)
    company.name = payload.name.strip()
    company.registration_no = (
        payload.registration_no.strip() if payload.registration_no else None
    )
    company.tax_no = payload.tax_no.strip() if payload.tax_no else None
    company.address = payload.address
    company.contact_email = str(payload.contact_email) if payload.contact_email else None
    company.industry = payload.industry.strip() if payload.industry else None
    company.services = payload.services
    company.team_summary = payload.team_summary
    db.commit()
    db.refresh(company)
    return company
