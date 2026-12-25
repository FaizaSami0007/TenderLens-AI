# Information Architecture & Navigation Hierarchy

## 1. Sitemap & Navigation Grouping
To prevent sidebar overcrowding, the 11 proposed navigation items are organized into **4 clear functional groups**, separating primary daily tender work, company readiness, workspace outputs, and utilities:

```mermaid
flowchart TD
    Root[TenderLens AI]
    Root --> Public[Public & Auth]
    Public --> L[Landing /]
    Public --> Log[Login /login]
    Public --> Reg[Register /register]
    Public --> Onb[Onboarding /onboarding]

    Root --> App[Authenticated Workspace]
    App --> G1[Core Workflow]
    G1 --> Dash[Dashboard /dashboard]
    G1 --> Lib[Tender Library /tenders]
    G1 --> Up[Upload Tender /tenders/upload]

    App --> G2[Company Readiness]
    G2 --> Prof[Company Profile /company/profile]
    G2 --> Docs[Company Documents /company/documents]

    App --> G3[Analysis & Bid Outputs]
    G3 --> Comp[Compliance Center /compliance]
    G3 --> Bid[Bid Workspace /bid-workspace]
    G3 --> Dead[Deadlines /deadlines]
    G3 --> Rep[Reports /reports]

    App --> G4[System]
    G4 --> Set[Settings /settings]
    G4 --> Help[Help & Guide /help]
```

### Tender-Scoped Sub-Navigation (Contextual Tabs inside `/tenders/:id`)
Screens `08`–`11` and `14`–`18` operate within a selected tender's context via clean horizontal tabs inside the Tender Workspace:
- **Overview** (`Screen 09`) | **Processing** (`Screen 08`, shown while active/failed) | **Requirements** (`Screen 10` & `Screen 11` Drawer) | **Evidence Matching** (`Screen 14`) | **Compliance** (`Screen 15`) | **AI Assistant** (`Screen 16`) | **Bid Draft** (`Screen 17`) | **Report** (`Screen 18`).

## 2. Sidebar Navigation Specification
| Group | Label | Icon (Lucide) | Route | Primary Nav Justification |
|---|---|---|---|---|
| **Core** | Dashboard | `LayoutDashboard` | `/dashboard` | Central overview & quick actions |
| **Core** | Tender Library | `FolderKanban` | `/tenders` | Primary entry to all tender workspaces |
| **Core** | Upload Tender | `UploadCloud` | `/tenders/upload` | High-frequency primary CTA |
| **Company** | Company Profile | `Building2` | `/company/profile` | Profile, services & past projects |
| **Company** | Company Documents | `FileCheck2` | `/company/documents` | Evidence library & verification |
| **Bid & Review** | Compliance Center | `ShieldCheck` | `/compliance` | Cross-tender or active compliance checklist |
| **Bid & Review** | Bid Workspace | `FileEdit` | `/bid-workspace` | Proposal drafting workspace |
| **Bid & Review** | Deadlines | `CalendarClock` | `/deadlines` | Submission & milestone tracking |
| **Bid & Review** | Reports | `FileBarChart2` | `/reports` | Generated analysis reports |
| **Utility (Bottom)** | Settings | `Settings` | `/settings` | Account & company security settings |
| **Utility (Bottom)** | Help | `HelpCircle` | `/help` | Guide, glossary & disclaimers |

- **Collapsed Sidebar (`64px`):** Shows icons with `Tooltip` labels on hover/focus; toggle button at bottom of rail.
- **Mobile Navigation (`< 768px`):** Sidebar collapses into a hamburger-triggered slide-over drawer (`< 768px`), with a sticky top header showing current page title.
- **Breadcrumb Strategy:** Shown in the top bar for nested routes (e.g., `Tender Library / KPITB Cloud Migration RFP / Requirements`).
- **Could-Have Feature (`FR-CMP-001` — Tender Comparison):** Excluded from primary sidebar to avoid clutter; accessed via a secondary `"Compare Selected"` button on **Tender Library (`Screen 06`)** opening `/tenders/compare` when enabled.
