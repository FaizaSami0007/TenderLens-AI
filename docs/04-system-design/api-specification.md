# API Specification — Endpoint Index

Base path: `/api/v1` (aligned with `.env.example` and `ADR-009`). Full request/response schemas, status codes, pagination, and error envelopes are defined in [api-contracts.md](api-contracts.md).

| Module | Endpoints |
|---|---|
| **Auth** | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`, `POST /auth/password-reset` |
| **Company** | `GET/PUT /company/profile`, `POST /company/projects`, `POST/GET /company/documents`, `GET/DELETE /company/documents/{id}`, `GET /company/documents/{id}/pages`, `POST /company/documents/{id}/reprocess`, `PATCH /company/documents/{id}` |
| **Tenders** | `POST/GET /tenders`, `GET/PATCH/DELETE /tenders/{id}`, `POST /tenders/{id}/archive`, `POST/GET /tenders/{id}/documents`, `GET/DELETE /tenders/{id}/documents/{doc_id}`, `GET /tenders/{id}/documents/{doc_id}/pages`, `POST /tenders/{id}/documents/{doc_id}/reprocess`, `GET /tenders/compare` *(Could)* |
| **Analysis** | `POST /tenders/{id}/analyze`, `GET /tenders/{id}/jobs/{job_id}`, `POST /tenders/{id}/jobs/{job_id}/retry`, `GET /tenders/{id}/analysis-history`, `GET /tenders/{id}/requirements`, `GET/PATCH /requirements/{id}` |
| **Matching & Compliance** | `POST /tenders/{id}/match`, `POST /requirements/{id}/evidence`, `DELETE /requirements/{id}/evidence/{link_id}`, `GET /tenders/{id}/compliance` |
| **Q&A & Bid** | `POST /tenders/{id}/questions`, `POST/GET /tenders/{id}/proposals`, `PATCH /proposals/{id}` |
| **Reports & Deadlines** | `GET /tenders/{id}/report`, `GET /tenders/{id}/report/export`, `GET/POST /tenders/{id}/deadlines`, `PATCH /deadlines/{id}` |
| **Health** | `GET /health` |
| **Compliance & Evidence (Phase 8)** | `GET /api/v1/requirements/{id}/candidates`, `GET/POST /api/v1/requirements/{id}/evidence`, `DELETE /api/v1/requirements/{id}/evidence/{link_id}`, `PUT /api/v1/requirements/{id}/compliance`, `GET /api/v1/requirements/{id}/audit-history`, `GET /api/v1/tenders/{id}/compliance`, `PATCH /api/v1/company/documents/{id}/validity` |
| **Tender Assistant & RAG (Phase 9)** | `GET/POST /api/v1/tenders/{id}/conversations`, `GET/DELETE /api/v1/conversations/{id}`, `POST /api/v1/conversations/{id}/messages`, `GET /api/v1/tenders/{id}/retrieve` |
| **Proposal Workspace (Phase 10)** | `GET/POST /api/v1/tenders/{id}/proposal`, `POST /api/v1/tenders/{id}/proposal/populate`, `PATCH /api/v1/tenders/{id}/proposal/sections/{key}`, `GET/PUT /api/v1/tenders/{id}/proposal/compliance-matrix`, `GET/POST /api/v1/tenders/{id}/proposal/versions`, `POST /api/v1/tenders/{id}/proposal/versions/{vid}/restore`, `GET /api/v1/tenders/{id}/proposal/export`, `GET/POST /api/v1/company/projects` |
