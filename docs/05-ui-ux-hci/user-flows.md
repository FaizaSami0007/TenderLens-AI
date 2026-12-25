# User Flows

## 1. Primary End-to-End Tender Analysis Flow
```mermaid
flowchart TD
    A[Sign in SCR-02] --> B[Dashboard SCR-05]
    B --> C[Upload Tender PDF SCR-07]
    C --> D{File valid?}
    D -- No --> E[Show inline validation guidance]
    E --> C
    D -- Yes --> F[Processing Status SCR-08: Extract & AI Analyze]
    F --> G{Analysis succeeded?}
    G -- No --> H[Show safe error & Retry Analysis]
    H --> F
    G -- Yes --> I[Requirements Explorer SCR-10 & Detail SCR-11]
    I --> J[User reviews / edits / confirms requirements]
    J --> K[Evidence Matching SCR-14]
    K --> L[Compliance Center SCR-15: Review gaps & notes]
    L --> M[AI Assistant SCR-16 / Bid Workspace SCR-17 / Reports SCR-18]
```

## 2. Company Evidence Lifecycle Flow (`SCR-13`)
```mermaid
flowchart LR
    U[Upload Evidence] --> S1[Uploaded]
    S1 --> S2[Extracted: Metadata & Expiry]
    S2 --> R{Human Review}
    R --> S3[Reviewed]
    S3 --> S4[Verified]
    S4 --> M[Eligible for Matched status in SCR-14]
```

## 3. Tender Q&A Flow (`SCR-16`)
```mermaid
flowchart TD
    Q[User submits question] --> R[Retrieve top tender chunks]
    R --> C{Supporting passage found?}
    C -- Yes --> A[Render grounded answer + clickable page citations]
    C -- No --> N[Render explicit Not Found in Tender message]
```

## 4. Error Recovery Principle
If extraction or AI analysis fails, retain the uploaded file, display a safe explanation without technical stack traces, and offer `"Retry Analysis"` or manual review. Never silently convert failed extraction into an empty successful analysis.
