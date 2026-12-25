"""SQLAlchemy ORM models package — imports all 16 models for Alembic metadata discovery."""

from app.models.ai_analysis_history import AIAnalysisHistory
from app.models.analysis_job import AnalysisJob
from app.models.company import Company
from app.models.company_document import CompanyDocument
from app.models.company_membership import CompanyMembership
from app.models.company_project import CompanyProject
from app.models.compliance_audit_history import ComplianceAuditHistory
from app.models.compliance_result import ComplianceResult
from app.models.document_chunk import DocumentChunk
from app.models.document_page import DocumentPage
from app.models.proposal_draft import ProposalDraft
from app.models.requirement_evidence import RequirementEvidence
from app.models.tender import Tender
from app.models.tender_deadline import TenderDeadline
from app.models.tender_document import TenderDocument
from app.models.tender_requirement import TenderRequirement
from app.models.user import User

__all__ = [
    "AIAnalysisHistory",
    "AnalysisJob",
    "Company",
    "CompanyDocument",
    "CompanyMembership",
    "CompanyProject",
    "ComplianceAuditHistory",
    "ComplianceResult",
    "DocumentChunk",
    "DocumentPage",
    "ProposalDraft",
    "RequirementEvidence",
    "Tender",
    "TenderDeadline",
    "TenderDocument",
    "TenderRequirement",
    "User",
]
