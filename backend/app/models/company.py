"""Company ORM model."""

from sqlalchemy import Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Company(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Company workspace and profile."""

    __tablename__ = "companies"
    __table_args__ = (
        Index(
            "uq_companies_registration_no_not_null",
            "registration_no",
            unique=True,
            postgresql_where=text("registration_no IS NOT NULL"),
        ),
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    registration_no: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tax_no: Mapped[str | None] = mapped_column(String(100), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    services: Mapped[str | None] = mapped_column(Text, nullable=True)
    team_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    memberships: Mapped[list["CompanyMembership"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )
    documents: Mapped[list["CompanyDocument"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )
    projects: Mapped[list["CompanyProject"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )
    tenders: Mapped[list["Tender"]] = relationship(  # noqa: F821
        back_populates="company",
        cascade="all, delete-orphan",
    )
