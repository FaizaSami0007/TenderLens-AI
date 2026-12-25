# Design System — TenderLens AI

## 1. Visual Identity & Color Palette
TenderLens AI uses a calm, high-trust **Navy / Teal / Neutral** SaaS palette designed for long-form document review. No color is ever used alone to communicate status (`NFR-ACC-002`).

### Base & Semantic Tokens
| Token Name | Hex Value | Semantic Role | Usage |
|---|---|---|---|
| `--color-navy-900` | `#172B4D` | **Primary** | Sidebar, primary headings, brand mark, active nav |
| `--color-teal-600` | `#168C85` | **Secondary / Action** | Primary CTA buttons, progress bars, active links |
| `--color-teal-700` | `#11706A` | **Primary Hover** | Hover/pressed state for primary Teal actions |
| `--color-bg-canvas` | `#F5F7FA` | **Background** | Main workspace canvas |
| `--color-surface` | `#FFFFFF` | **Surface** | Cards, tables, drawers, dialogs, form containers |
| `--color-border` | `#E4E7EC` | **Border** | Hairline dividers, card borders, table rules |
| `--color-text-primary` | `#243247` | **Text** | Body copy, table cells, labels |
| `--color-text-muted` | `#667085` | **Muted Text** | Captions, metadata, timestamps, placeholders |
| `--color-success` | `#168C85` | **Success / Matched** | `Matched` badge (paired with check icon + label) |
| `--color-warning` | `#D69E36` | **Warning / Needs Verification** | `Needs Verification` & `Pending Review` badges (paired with alert-triangle icon) |
| `--color-error` | `#D9534F` | **Error / Gap Identified** | `Gap Identified`, `Failed`, destructive actions (paired with x-circle/alert icon) |
| `--color-info` | `#2563EB` | **Information** | Processing stages, AI-extracted candidate tags, informational banners |
| `--color-focus` | `#168C85` | **Focus Ring** | `2px solid #168C85` with `2px` offset on all keyboard-focused controls |

*Note:* Added `--color-info` (`#2563EB`) and `--color-teal-700` (`#11706A`) as refinements to the base palette to distinguish informational AI-candidate tags from `Matched` success states and provide accessible hover contrast.

---

## 2. Typography
- **Font Family:** `Inter`, system-ui, `-apple-system`, `Segoe UI`, `Roboto`, `sans-serif`. Monospace (`JetBrains Mono`, `monospace`) for reference numbers, checksums, and page citations.

| Style | Size | Line Height | Weight | Usage |
|---|---|---|---|---|
| **Display** | `32px` (`2rem`) | `40px` (`1.25`) | `700` (Bold) | Landing page hero headline |
| **Page Heading (H1)** | `24px` (`1.5rem`) | `32px` (`1.33`) | `600` (SemiBold) | Screen titles |
| **Section Heading (H2)** | `18px` (`1.125rem`) | `26px` (`1.44`) | `600` (SemiBold) | Panel/section titles |
| **Body** | `15px` (`0.9375rem`) | `22px` (`1.47`) | `400` (Regular) | Requirement text, descriptions, Q&A |
| **Label** | `13px` (`0.8125rem`) | `18px` (`1.38`) | `500` (Medium) | Form labels, nav items, tab labels |
| **Caption** | `12px` (`0.75rem`) | `16px` (`1.33`) | `400` (Regular) | Timestamps, helper text, page citations |
| **Table Text** | `14px` (`0.875rem`) | `20px` (`1.43`) | `400` / `500` | Data table cells & headers |
| **Button Text** | `14px` (`0.875rem`) | `20px` (`1.43`) | `600` (SemiBold) | Buttons & primary CTAs |

---

## 3. Spacing, Grid & Layout
- **Spacing Scale:** `4px` base unit (`4`, `8`, `12`, `16`, `20`, `24`, `32`, `40`, `48`, `64`).
- **Layout Dimensions:**
  - Sidebar width: `248px` expanded (`64px` collapsed icon-rail).
  - Top header height: `56px` sticky.
  - Max content container width: `1360px` (`12-column` CSS Grid, `24px` gutter on desktop, `16px` on tablet/mobile).
  - Card padding: `20px` (`16px` on mobile); Form field vertical gap: `16px`; Table cell padding: `12px 16px`.
- **Breakpoints:** Mobile (`< 768px`), Tablet (`768px – 1023px`), Laptop (`1024px – 1279px`), Desktop (`>= 1280px`).

---

## 4. Component Specifications (25 Standard Components)

| Component | Purpose | Appearance & Sizes | Variants | States | Interaction & Accessibility |
|---|---|---|---|---|---|
| **Primary Button** | Main screen CTA | Solid Teal `#168C85`, white text, `6px` radius; `sm` (32px), `md` (40px), `lg` (44px) | Solid Teal | Default, Hover (`#11706A`), Focus, Disabled (50% opacity), Loading (spinner + label) | `<button>`, `aria-busy` during loading, Enter/Space activation |
| **Secondary Button** | Alternative action | White surface, `1px solid #E4E7EC`, `#243247` text; `sm`/`md`/`lg` | Outline, Ghost | Default, Hover (`#F5F7FA`), Focus, Disabled, Loading | `<button>`, visible focus ring |
| **Destructive Button** | Delete / Reject action | Solid `#D9534F` or outline red; `sm`/`md` | Solid Red, Outline Red | Default, Hover, Focus, Disabled, Loading | Requires confirmation dialog for irreversible deletes |
| **Icon Button** | Compact toolbar action | `36px`/`40px` square, `6px` radius | Ghost, Outline | Default, Hover, Focus, Disabled | Mandatory `aria-label` and visible `Tooltip` on hover/focus |
| **Text Input** | Single-line data entry | White bg, `1px solid #E4E7EC`, `40px` height, `6px` radius | Default, With Prefix/Suffix (e.g. password eye) | Default, Focus, Error (`#D9534F` border + inline message), Disabled, ReadOnly | Explicit `<label for>`, `aria-invalid`, `aria-describedby` for errors |
| **Select** | Controlled choice | `40px` height, chevron-down icon | Single Select, Searchable Select | Default, Open, Focus, Error, Disabled | Keyboard arrow navigation, Escape to close |
| **Date Picker** | Deadline / expiry entry | Input + calendar popover (`YYYY-MM-DD`) | Date, Date+Time | Default, Open, Focus, Error, Disabled | Supports both direct keyboard typing and calendar grid |
| **Search Field** | Filter lists/tables | `40px` height, search icon left, clear `X` button right | Toolbar Search, Global Search | Empty, Typing, Clearable, Focus | `role="searchbox"`, Escape clears query |
| **File Uploader** | PDF & evidence intake | Dashed `#E4E7EC` dropzone (`140px` min-height), icon + constraints text | Dropzone, Compact Inline | Idle, Drag-Over (Teal border), Validating, Uploading (progress bar), Error, Complete | Keyboard-activatable Browse button, announces validation errors via `aria-live` |
| **Status Badge** | Lifecycle & match state | Pill (`9999px` radius), `12px` SemiBold, icon + text | `Matched` (Teal), `Gap Identified` (Red), `Needs Verification` (Amber), `AI Candidate` (Blue), `Neutral` | Static, Interactive (filter chip) | Always includes icon + text label (never color alone) |
| **Alert** | Inline guidance/warnings | Soft-tinted banner with `4px` left accent border + icon | Info, Success, Warning (e.g., non-legal disclaimer), Error | Static, Dismissible | `role="alert"` for errors/warnings, `role="status"` for info |
| **Tooltip** | Explain procurement terms | Dark Navy `#172B4D` bg, white text, `12px`, max `260px` width | Top, Bottom, Left, Right | Closed, Open (hover/focus) | `role="tooltip"`, Escape dismisses, never holds critical form errors |
| **Dialog (Modal)** | Confirmations & focused forms | Centered `#FFFFFF` card, max `520px` width, backdrop scrim | Confirmation, Form Dialog | Open, Closing | `role="dialog"`, `aria-modal="true"`, focus trap, Escape closes |
| **Drawer** | Detail inspection without losing list context | Right-side slide-over (`480px`–`600px` desktop, full-width mobile) | Detail Drawer, Source Preview Drawer | Open, Closing | Focus trap, Escape closes, restores focus to trigger |
| **Tabs** | Sub-view switching | Horizontal underline (`2px` Teal active indicator) | Line Tabs, Pill Tabs | Active, Inactive, Hover, Focus | `role="tablist"`, Left/Right arrow key switching |
| **Breadcrumb** | Hierarchy orientation | `13px` muted text with `/` chevron, current page bold | Standard | Static, Linkable | `<nav aria-label="Breadcrumb">` |
| **Pagination** | Large list navigation | Prev / Page numbers / Next + item count | Standard | Active, Disabled, Hover | `aria-current="page"` on active page |
| **Data Table** | Structured requirements/tenders | White surface, `#F5F7FA` header, `1px` row dividers | Standard, Selectable | Default, Hover Row, Sorted, Empty, Loading | `<th scope="col">`, `aria-sort`, stacks to cards on mobile |
| **Empty State** | Zero-data guidance | Centered icon, clear heading, 1-line explanation, primary CTA | First-Time Empty, Filtered Empty | Static | Never leaves a blank white screen |
| **Loading Skeleton** | Perceived performance | `#E4E7EC` pulse blocks matching target layout | Table Skeleton, Card Skeleton, Text Skeleton | Animating (respects `prefers-reduced-motion`) | `aria-busy="true"` on container |
| **Progress Indicator** | Async upload/AI stages | Linear bar (`0–100%`) or multi-step stepper | Determinate Bar, Stage Stepper | In Progress, Completed, Failed | `role="progressbar"`, `aria-valuenow` |
| **Toast Notification** | Transient action feedback | Bottom-right floating card, `4s` auto-dismiss (errors persist) | Success, Info, Warning, Error | Visible, Dismissed | `aria-live="polite"` (or `assertive` for errors) |
| **Dropdown Menu** | Row/user actions | White popover, `1px` border, subtle shadow | Action Menu, User Menu | Closed, Open, Item Focused | `role="menu"`, arrow key navigation |
| **Sidebar** | Primary workspace navigation | `#172B4D` Navy rail, `248px` wide, grouped links | Expanded, Collapsed (`64px`), Mobile Drawer | Active, Hover, Focus | `<nav aria-label="Main navigation">`, `aria-current="page"` |
| **Top Navigation** | Context & global actions | `56px` white bar, breadcrumb left, company badge & user menu right | Authenticated Header, Public Header | Default | Skip-to-content link as first focusable element |
