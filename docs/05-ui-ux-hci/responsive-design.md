# Responsive Design Specification

TenderLens AI is **desktop-first** for side-by-side document review (`SCR-10`–`SCR-17`) while ensuring all core lookup, status-checking, and approval workflows remain usable on tablet and mobile.

## 1. Breakpoint Strategy
| Tier | Viewport Width | Layout Grid | Primary Use Case |
|---|---|---|---|
| **Desktop** | `>= 1280px` | 12-col (`24px` gutter), `248px` expanded sidebar | Full side-by-side review, drawers, split-pane matching & AI chat |
| **Laptop** | `1024px – 1279px` | 12-col (`20px` gutter), `248px` or `64px` collapsed sidebar | Standard office laptop workflow |
| **Tablet** | `768px – 1023px` | 8-col (`16px` gutter), `64px` collapsed sidebar (expandable) | Field review, checklist updates, deadline checks |
| **Mobile** | `< 768px` | 4-col (`16px` gutter), hidden sidebar (hamburger drawer) | Quick status check, deadline alerts, Q&A lookup |

## 2. Component & Layout Adaptations
- **Sidebar & Navigation:** Expanded (`248px`) on desktop → collapsible icon-rail (`64px`) on tablet/laptop → slide-over drawer triggered by top-left menu button on mobile (`< 768px`). Tender sub-tabs scroll horizontally with clear active underline.
- **Data Tables (`SCR-06`, `SCR-10`, `SCR-13`, `SCR-15`, `SCR-19`):** On `< 768px`, dense tables transform into **stacked detail cards** showing Title, Status Badge, Key Date/Page, and primary action button without horizontal clipping.
- **Split Views (`SCR-14` Matching, `SCR-16` AI Assistant, `SCR-17` Bid Workspace):** Side-by-side panes stack vertically on `< 1024px`. Source Passage Preview (`SCR-16`) opens in a bottom/slide-over drawer when a citation is tapped on mobile.
- **Forms (`SCR-07`, `SCR-12`):** 2-column desktop forms collapse to single-column full-width inputs on `< 768px`.
- **Dialogs & Drawers:** Right-side Drawers (`560px` on desktop) become full-width (`100vw`) slide-over sheets on mobile. Dialogs cap at `calc(100vw - 32px)`.
- **Touch Targets:** All interactive buttons, nav links, checkboxes, and citation chips maintain a minimum `44px × 44px` tap area on touch viewports.
