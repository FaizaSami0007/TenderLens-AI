# API Specification — Endpoint Index

Base path: `/api/v1` (aligned with `.env.example` and `ADR-009`). Full request/response schemas, status codes, pagination, and error envelopes are defined in [api-contracts.md](api-contracts.md).

| Module | Endpoints |
|---|---|
| **Auth** | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me`, `POST /auth/password-reset` |
| **Company** | `GET/PUT /company/profile`, `POST /company/projects`, `POST/GET /company/documents`, `PATCH /company/documents/{id}`, `GET /company/documents/{id}/download` |
| **Tenders** | `POST/GET /tenders`, `GET/PATCH/DELETE /tenders/{id}`, `POST /tenders/{id}/documents`, `GET /tenders/compare` *(Could)* |
| **Analysis** | `POST /tenders/{id}/analyze`, `GET /tenders/{id}/jobs/{job_id}`, `GET /tenders/{id}/requirements`, `PATCH /requirements/{id}` |
| **Matching & Compliance** | `POST /tenders/{id}/match`, `POST /requirements/{id}/evidence`, `DELETE /requirements/{id}/evidence/{link_id}`, `GET /tenders/{id}/compliance` |
| **Q&A & Bid** | `POST /tenders/{id}/questions`, `POST/GET /tenders/{id}/proposals`, `PATCH /proposals/{id}` |
| **Reports & Deadlines** | `GET /tenders/{id}/report`, `GET /tenders/{id}/report/export`, `GET/POST /tenders/{id}/deadlines`, `PATCH /deadlines/{id}` |
| **Health** | `GET /health` |
