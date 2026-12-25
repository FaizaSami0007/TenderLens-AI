# ADR-010: Database Migration Strategy — Alembic with SQLAlchemy 2.x

- **Status:** Accepted
- **Date:** 2026-12-25

## 1. Problem
Ensure all PostgreSQL schema changes, constraints, and indexes are version-controlled, repeatable, and safe across dev and production.

## 2. Decision
Use **Alembic** paired with **SQLAlchemy 2.x** declarative models (`backend/migrations/`).
- **Rules:** Never use `Base.metadata.create_all()` in production; every schema change requires a reviewed Alembic migration script with `upgrade()` and `downgrade()` (or forward-fix strategy without destructive data loss).
