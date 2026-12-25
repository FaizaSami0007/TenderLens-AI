# Entity-Relationship Diagram (ERD)

Corresponds 1:1 with [database-design.md](database-design.md) and [data-dictionary.md](data-dictionary.md) (16 entities).

```mermaid
erDiagram
    users ||--o{ company_memberships : "has"
    companies ||--o{ company_memberships : "has"
    companies ||--o{ company_documents : "owns"
    companies ||--o{ company_projects : "owns"
    companies ||--o{ tenders : "owns"

    tenders ||--o{ tender_documents : "contains"
    tenders ||--o{ tender_requirements : "has"
    tenders ||--o{ analysis_jobs : "tracks"
    tenders ||--o{ ai_analysis_history : "logs"
    tenders ||--o{ proposal_drafts : "has"
    tenders ||--o{ tender_deadlines : "tracks"

    tender_documents ||--o{ document_pages : "extracts"
    tender_documents ||--o{ document_chunks : "chunks"
    tender_documents ||--o{ analysis_jobs : "processed_by"

    tender_requirements ||--o{ requirement_evidence : "linked_to"
    company_documents ||--o{ requirement_evidence : "supports"
    company_projects ||--o{ requirement_evidence : "supports"
    tender_requirements ||--|| compliance_results : "has_result"

    users {
        uuid id PK
        string email UK
        string full_name
        string password_hash
        boolean is_active
    }
    companies {
        uuid id PK
        string name
        string registration_no UK
        string tax_no
    }
    company_memberships {
        uuid id PK
        uuid user_id FK
        uuid company_id FK
        string role
    }
    company_documents {
        uuid id PK
        uuid company_id FK
        string storage_key UK
        string document_type
        date expiry_date
        string status
    }
    company_projects {
        uuid id PK
        uuid company_id FK
        string title
        date completion_date
    }
    tenders {
        uuid id PK
        uuid company_id FK
        string title
        string reference_no
        string authority
        string jurisdiction
        timestamptz submission_deadline
        string status
    }
    tender_documents {
        uuid id PK
        uuid tender_id FK
        uuid company_id FK
        string storage_key UK
        string checksum_sha256
        int page_count
        boolean ocr_used
    }
    document_pages {
        uuid id PK
        uuid tender_document_id FK
        int page_no
        text raw_text
        boolean ocr_used
    }
    document_chunks {
        uuid id PK
        uuid tender_document_id FK
        uuid tender_id FK
        int page_no
        tsvector search_vector
    }
    analysis_jobs {
        uuid id PK
        uuid tender_id FK
        uuid tender_document_id FK
        string status
        int progress_pct
    }
    tender_requirements {
        uuid id PK
        uuid tender_id FK
        string category
        text requirement_text
        string mandatory
        int page_no
        string review_status
    }
    requirement_evidence {
        uuid id PK
        uuid requirement_id FK
        uuid company_document_id FK
        uuid company_project_id FK
        string link_source
    }
    compliance_results {
        uuid id PK
        uuid requirement_id UK,FK
        string status
        uuid reviewer_id FK
    }
    proposal_drafts {
        uuid id PK
        uuid tender_id FK
        int version
        jsonb content_json
    }
    tender_deadlines {
        uuid id PK
        uuid tender_id FK
        string label
        timestamptz due_at
        string status
    }
    ai_analysis_history {
        uuid id PK
        uuid tender_id FK
        string task_type
        string model_id
        string prompt_version
        string status
    }
```
