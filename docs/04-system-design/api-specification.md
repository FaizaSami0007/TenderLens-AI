# API Specification — Draft

Base path: `/api/v1`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Authenticate |
| POST | `/auth/logout` | Terminate session |
| GET | `/auth/me` | Current user identity, role & company |
| GET | `/company/profile` | Read company profile |
| PUT | `/company/profile` | Update company profile |
| POST | `/company/documents` | Upload company evidence |
| GET | `/company/documents` | List/search company evidence |
| PATCH | `/company/documents/{document_id}` | Update metadata or review/verify status |
| POST | `/tenders` | Create tender workspace |
| GET | `/tenders` | List/search tenders |
| GET | `/tenders/compare` | Compare 2–4 tenders (Could) |
| GET | `/tenders/{tender_id}` | Tender details |
| POST | `/tenders/{tender_id}/documents` | Upload tender PDF |
| POST | `/tenders/{tender_id}/analyze` | Start analysis job |
| GET | `/tenders/{tender_id}/jobs/{job_id}` | Poll analysis job status |
| GET | `/tenders/{tender_id}/requirements` | List extracted requirements |
| PATCH | `/requirements/{requirement_id}` | Review/edit/confirm/reject requirement |
| POST | `/tenders/{tender_id}/match` | Run evidence matching |
| POST | `/requirements/{requirement_id}/evidence` | Manually link evidence / override status |
| GET | `/tenders/{tender_id}/compliance` | Get compliance checklist & completeness |
| GET | `/tenders/{tender_id}/deadlines` | List tender deadlines & milestones |
| POST | `/tenders/{tender_id}/deadlines` | Create/confirm deadline |
| PATCH | `/deadlines/{deadline_id}` | Update/confirm deadline |
| POST | `/tenders/{tender_id}/questions` | Ask source-grounded question |
| POST | `/tenders/{tender_id}/proposals` | Create/edit proposal draft |
| GET | `/tenders/{tender_id}/report` | Generate/get report |
| GET | `/tenders/{tender_id}/report/export` | Export downloadable report (Should) |

## API conventions
- Use JSON for normal request/response bodies and multipart upload for files.
- Return consistent error objects with a safe message and request ID.
- Validate input at API boundaries.
- Enforce authentication and company-level authorization on every protected endpoint.
- Long-running analysis should return a job identifier and expose processing status.
- Do not return internal stack traces or provider secrets.
