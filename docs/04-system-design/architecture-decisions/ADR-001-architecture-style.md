# ADR-001: Architecture Style — Modular Monolith

- **Status:** Proposed (Recommended)
- **Date:** 2026-12-25

## 1. Problem
Select an application architecture style for TenderLens AI that supports clear module boundaries (auth, companies, documents, extraction, AI, matching, retrieval, reports) while remaining deployable, testable, and maintainable by a student developer / small team.

## 2. Alternatives Considered
1. **Unstructured Monolith:** Single flat codebase with tightly coupled routes and DB queries.
2. **Modular Monolith:** Single FastAPI deployable unit with strict internal module/service boundaries and single PostgreSQL database.
3. **Microservices:** Separate services for Auth, Extraction/OCR, AI/RAG, and Reporting with inter-service HTTP/message-bus communication.

## 3. Comparison
| Criterion | Unstructured Monolith | Modular Monolith | Microservices |
|---|---|---|---|
| Complexity & Ops Cost | Low | Low | High (multiple deploys, network retries, distributed tracing) |
| Maintainability | Poor as features grow | High (clean service interfaces) | High if staffed, over-engineered for 1 developer |
| Testing | Easy E2E, messy unit tests | Easy unit + integration + E2E | Complex contract & integration testing |
| Student MVP Suitability | Risk of spaghetti code | **Optimal** | Excessive overhead |

## 4. Recommendation & Consequences
Adopt a **Modular Monolith** (FastAPI backend + React/Vite SPA + PostgreSQL).
- **Consequences:** All modules share one transaction boundary and deployment pipeline; modules communicate via typed Python service interfaces (not direct cross-module table mutations), making future extraction of heavy workers (e.g., OCR/AI) straightforward if scale demands.
- **Human Approval:** Required at Milestone Gate `G3`.
