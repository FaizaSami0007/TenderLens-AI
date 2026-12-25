# API Contracts (`/api/v1`)

Base URL: `/api/v1` | Format: `application/json` (and `multipart/form-data` for file uploads).

## 1. Conventions: Pagination, Sorting, Idempotency & Errors
- **Pagination:** `?page=1&page_size=20` (max 100) → `{ "items": [...], "total": 42, "page": 1, "page_size": 20 }`.
- **Sorting & Filtering:** `?sort_by=submission_deadline&sort_dir=asc&status=Completed&q=cloud`.
- **Idempotency:** `POST /tenders/{id}/analyze` enforces DB partial-unique active job lock (`409 Conflict` if already running); `PUT /company/profile` is idempotent.
- **Standard Error Envelope:**
```json
{
  "error": {
    "code": "INVALID_FILE_TYPE",
    "message": "Unsupported file format. Please upload a valid PDF document.",
    "request_id": "req_8f92a1c4",
    "details": []
  }
}
```

---

## 2. Endpoint Contracts by Module

### Module 1: Authentication (`FR-AUTH-001`–`006`)
| Method | Path | Auth | Purpose | Status Codes |
|---|---|---|---|---|
| `POST` | `/auth/register` | Public | Create user + company workspace | `201`, `409`, `422` |
| `POST` | `/auth/login` | Public | Issue JWT access token + HttpOnly refresh cookie | `200`, `401`, `429` |
| `POST` | `/auth/logout` | Bearer | Increment `token_version` & clear refresh cookie | `200`, `401` |
| `GET` | `/auth/me` | Bearer | Return user id, name, email, role, `company_id` | `200`, `401` |
| `POST` | `/auth/password-reset` | Public | Request/confirm password reset (`Should`) | `200`, `400` |

Example `GET /api/v1/auth/me` (`200 OK`):
```json
{
  "id": "b1a7e2c0-1111-4444-8888-222233334444",
  "full_name": "Tariq Mahmood",
  "email": "tariq@lahoresoft.pk",
  "company_id": "c9f01234-5555-4444-8888-666677778888",
  "role": "Company Admin"
}
```

### Module 2: Company Profile & Evidence (`FR-COMP-001`–`006`)
| Method | Path | Auth / Role | Purpose | Status Codes |
|---|---|---|---|---|
| `GET` | `/company/profile` | Member | Get company profile & projects | `200`, `401`, `403` |
| `PUT` | `/company/profile` | Admin / Officer | Update company profile | `200`, `403`, `422` |
| `POST` | `/company/projects` | Admin / Officer | Add past project | `201`, `422` |
| `POST` | `/company/documents` | Admin / Officer | Upload evidence (`multipart/form-data`) | `201`, `400`, `413` |
| `GET` | `/company/documents` | Member | List/search evidence (`?status=&type=&q=`) | `200` |
| `PATCH` | `/company/documents/{document_id}` | Admin / Reviewer | Update metadata or set `Reviewed`/`Verified` | `200`, `403`, `404`, `422` |
| `GET` | `/company/documents/{document_id}/download` | Member | Authorized private file stream | `200`, `403`, `404` |

### Module 3: Tenders & Documents (`FR-TEND-001`–`002`, `FR-DOC-001`–`002`)
| Method | Path | Auth / Role | Purpose | Status Codes |
|---|---|---|---|---|
| `POST` | `/tenders` | Admin / Officer | Create tender (requires `title`, `authority`, `jurisdiction`) | `201`, `422` |
| `GET` | `/tenders` | Member | List/search/filter company tenders | `200` |
| `GET` | `/tenders/{tender_id}` | Member | Get tender overview & counts | `200`, `403`, `404` |
| `PATCH` | `/tenders/{tender_id}` | Admin / Officer | Update tender metadata | `200`, `403`, `404` |
| `DELETE` | `/tenders/{tender_id}` | Admin / Officer | Delete tender & cascade child records | `204`, `403`, `404` |
| `POST` | `/tenders/{tender_id}/documents` | Admin / Officer | Upload & validate tender PDF (`<= 20 MB`, `%PDF-`) | `201`, `400`, `413`, `415` |

Example `POST /api/v1/tenders` Request & `201` Response:
```json
// Request
{
  "title": "KPITB Cloud Migration Services RFP",
  "reference_no": "KP-2026-04",
  "authority": "KPPRA",
  "jurisdiction": "Khyber Pakhtunkhwa",
  "category": "IT / Cloud Services",
  "submission_deadline": "2026-01-10T11:00:00+05:00"
}
```

### Module 4: Analysis & Requirements (`FR-AI-001`–`004`)
| Method | Path | Auth / Role | Purpose | Status Codes |
|---|---|---|---|---|
| `POST` | `/tenders/{tender_id}/analyze` | Admin / Officer | Enqueue async extraction & AI job | `202`, `404`, `409` |
| `GET` | `/tenders/{tender_id}/jobs/{job_id}` | Member | Poll job status, stage & `progress_pct` | `200`, `404` |
| `GET` | `/tenders/{tender_id}/requirements` | Member | List/filter extracted requirements | `200`, `404` |
| `PATCH` | `/requirements/{requirement_id}` | Officer / Reviewer | Edit text, category, mandatory, or `review_status` | `200`, `403`, `404`, `422` |

Example `GET /api/v1/tenders/{id}/jobs/{job_id}` (`200 OK`):
```json
{
  "job_id": "a1b2c3d4-0000-1111-2222-333344445555",
  "tender_id": "t9990000-1111-2222-3333-444455556666",
  "status": "Analyzing",
  "progress_pct": 65,
  "current_stage": "Extracting structured requirements",
  "error_code": null,
  "error_message": null
}
```

### Module 5: Matching & Compliance (`FR-MATCH-001`–`002`, `FR-CMPL-001`–`002`)
| Method | Path | Auth / Role | Purpose | Status Codes |
|---|---|---|---|---|
| `POST` | `/tenders/{tender_id}/match` | Officer / Reviewer | Run conservative evidence matching (`Needs Verification` / `Gap Identified`) | `200`, `404` |
| `POST` | `/requirements/{requirement_id}/evidence` | Officer / Reviewer | Manually link evidence & set status/rationale | `201`, `403`, `422` |
| `DELETE` | `/requirements/{requirement_id}/evidence/{link_id}` | Officer / Reviewer | Remove evidence link | `204`, `403`, `404` |
| `GET` | `/tenders/{tender_id}/compliance` | Member | Get checklist, counts, completeness % & disclaimer | `200`, `404` |

### Module 6: AI Assistant, Bid Workspace, Reports, Deadlines & Comparison
| Method | Path | Auth / Role | Purpose | Status Codes |
|---|---|---|---|---|
| `POST` | `/tenders/{tender_id}/questions` | Member | Ask source-grounded question (`FR-QA-001`) | `200`, `404`, `422` |
| `POST` | `/tenders/{tender_id}/proposals` | Officer / Reviewer | Generate/create versioned proposal draft (`FR-BID-001`) | `201`, `404` |
| `GET` | `/tenders/{tender_id}/proposals` | Member | List/get proposal draft versions | `200`, `404` |
| `PATCH` | `/proposals/{draft_id}` | Officer / Reviewer | Save edited proposal sections | `200`, `403`, `404` |
| `GET` | `/tenders/{tender_id}/report` | Member | Get structured Tender Analysis Report (`FR-REP-001`) | `200`, `404` |
| `GET` | `/tenders/{tender_id}/report/export` | Member | Download report (`?format=md\|pdf`) (`FR-REP-002`) | `200`, `404` |
| `GET` | `/tenders/{tender_id}/deadlines` | Member | List tender deadlines (`FR-DLN-001`) | `200`, `404` |
| `POST` | `/tenders/{tender_id}/deadlines` | Officer / Admin | Add deadline/milestone | `201`, `422` |
| `PATCH` | `/deadlines/{deadline_id}` | Officer / Admin | Confirm/edit deadline | `200`, `403`, `404` |
| `GET` | `/tenders/compare` | Member | Compare 2–4 company tenders (`?ids=...`) (`Could`) | `200`, `400`, `403` |
