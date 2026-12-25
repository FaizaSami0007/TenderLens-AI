# ADR-004: Database — PostgreSQL as Authoritative Persistence Layer

- **Status:** Accepted (Baseline Confirmed)
- **Date:** 2026-12-25

## 1. Problem
Select the primary relational database for TenderLens AI's users, companies, tenders, requirements, evidence links, compliance results, deadlines, and audit history.

## 2. Decision
Use **PostgreSQL** (local PostgreSQL 17.2 during development; managed PostgreSQL in production) accessed via SQLAlchemy 2.x.
- **Rationale:** Strong ACID transactions, native `UUID` and `TIMESTAMPTZ` types, `JSONB` for structured metadata/validation logs, `CHECK` constraints for lifecycle enums, and `pgvector` optionality without migrating engines.
- **Consequences:** Requires SQLAlchemy + Alembic migrations (`ADR-010`).
