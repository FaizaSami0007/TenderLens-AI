# 04 — System Architecture

## 1. Architecture style
A modular monolith is recommended for the initial release. Keep clear module boundaries without introducing microservice operational complexity.

## 2. Logical architecture
```mermaid
flowchart TD
    U[User] --> FE[React + TypeScript Frontend]
    FE --> API[FastAPI Backend]
    API --> AUTH[Authentication & Authorization]
    API --> DB[(PostgreSQL)]
    API --> FS[Private File Storage]
    API --> DOC[Document Processing Service]
    DOC --> PDF[PDF Text Extraction / OCR]
    DOC --> AI[Gemini AI Service]
    AI --> VAL[Structured Output Validation]
    VAL --> REQ[Requirement Repository]
    API --> MATCH[Evidence Matching & Compliance Service]
    MATCH --> DB
    API --> RAG[Retrieval / Tender Q&A]
    RAG --> DB
    RAG --> AI
    API --> REP[Report & Proposal Service]
```

## 3. Backend module boundaries
- `auth`: identity, sessions/tokens and authorization.
- `companies`: company profile and projects.
- `documents`: upload validation, storage and metadata.
- `tenders`: tender lifecycle and document metadata.
- `extraction`: PDF text/OCR and page mapping.
- `ai`: provider adapter, prompt registry and schema validation.
- `matching`: deterministic evidence linking and review status.
- `retrieval`: chunking, embeddings and source-grounded retrieval.
- `reports`: report assembly and export.

## 4. Data flow
1. User uploads a PDF.
2. Backend validates file type, size and access.
3. File is stored privately and checksum/metadata recorded.
4. Extraction service produces page-aware text.
5. AI service extracts candidate structured requirements.
6. Backend validates schema and attaches source references.
7. User reviews and corrects extracted requirements.
8. Matching service compares requirements with company evidence.
9. User reviews matches/gaps/uncertainties.
10. Report and draft services generate editable outputs from reviewed data.

## 5. Security boundaries
- Browser never receives the Gemini API key.
- Backend validates every resource access against company/workspace ownership.
- Files are not served from a public static directory.
- AI provider requests contain only necessary content.
- Logs must not expose secrets or unnecessary sensitive document content.
