# 05 — UI/UX and HCI Design Specification

## 1. Design Goal & Master Index
TenderLens AI is designed as a calm, high-trust, desktop-first SaaS decision-support workspace for small and medium IT/software companies. The interface visually distinguishes AI-generated candidates from human-verified records and never implies official legal eligibility or win probability.

This master document indexes the complete Phase 2 HCI & UI Design Baseline:
- **Visual Design System (Tokens, Typography, Spacing, 25 Components):** [design-system.md](design-system.md)
- **Information Architecture & Navigation:** [information-architecture.md](information-architecture.md)
- **Screen Inventory (20 Core + 1 Optional):** [screen-inventory.md](screen-inventory.md)
- **Detailed Screen Specifications (`SCR-01`–`SCR-20` + `SCR-OPT-01`):** [screen-specifications.md](screen-specifications.md)
- **Wireframes (12 Priority Screens):** [wireframe-specifications.md](wireframe-specifications.md)
- **User Flows (Mermaid):** [user-flows.md](user-flows.md)
- **Critical Interaction Design:** [interaction-design.md](interaction-design.md)
- **Responsive Design:** [responsive-design.md](responsive-design.md)
- **Accessibility Specification (WCAG 2.2 AA Target):** [accessibility-specification.md](accessibility-specification.md)
- **HCI Evaluation Matrix (Nielsen's 10 Heuristics):** [hci-evaluation-matrix.md](hci-evaluation-matrix.md)
- **Usability Test Plan:** [usability-test-plan.md](usability-test-plan.md)

## 2. Core Visual Tokens Summary
- **Primary Navy:** `#172B4D` | **Primary Teal:** `#168C85` (Hover `#11706A`) | **Canvas:** `#F5F7FA` | **Surface:** `#FFFFFF` | **Border:** `#E4E7EC`
- **Status Tokens (always paired with icon + text):** `Matched` (`#168C85`), `Needs Verification` (`#D69E36`), `Gap Identified` (`#D9534F`), `AI Candidate / Info` (`#2563EB`).
- **Typography:** `Inter`, body `15px`, headings `18px`–`24px`.

## 3. Design Quality Checklist
- Every primary screen defines loading, empty, error, and success states.
- AI-extracted requirements (`Pending Review`) and suggested matches (`Needs Verification`) are visually distinct from human-confirmed items (`Confirmed` / `Matched`).
- Source quotations and page/section references appear directly beside requirements and Q&A answers (`Recognition rather than recall`).
- All readiness percentages carry an explicit non-legal advisory disclaimer.
