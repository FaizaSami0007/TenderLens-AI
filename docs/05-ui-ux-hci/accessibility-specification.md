# Accessibility Specification (Target: WCAG 2.2 AA)

TenderLens AI targets **WCAG 2.2 Level AA** conformance as a design and implementation standard. *(Conformance is a design target; formal compliance will only be claimed after automated and manual assistive-technology testing in Phase 4.)*

## 1. Visual & Color Contrast
- Normal text (`< 18px` or `< 14px` bold) maintains >= **4.5:1** contrast against its background (`#243247` on `#FFFFFF` = 12.6:1; `#172B4D` on `#FFFFFF` = 14.1:1; `#FFFFFF` on `#168C85` = 4.1:1 → use `#11706A` or bold `14px+`/large text or verify button text contrast >= 4.5:1 by darkening primary Teal button surface to `#127872` where needed for small text).
- Large text (`>= 24px` or `>= 18.66px` bold) and UI borders/icons maintain >= **3:1** contrast.
- **Non-Color Status Encoding:** Every status (`Matched`, `Gap Identified`, `Needs Verification`, `Failed`, `Overdue`) pairs color with an explicit text label and a distinct Lucide icon.

## 2. Keyboard Navigation & Focus
- **Skip Link:** Every page includes a visually hidden `"Skip to main content"` link as the first focusable element.
- **Visible Focus:** Every interactive element displays a high-contrast `2px` focus ring (`outline: 2px solid #168C85; outline-offset: 2px`) on `:focus-visible`.
- **Tab Order & Traps:** Logical DOM order matches visual reading order. Dialogs (`role="dialog"`) and Drawers trap focus while open, close on `Escape`, and restore focus to the triggering element.
- **Custom Controls:** Tabs (`role="tablist"`), dropdown menus (`role="menu"`), and tables (`<th scope="col">`, `aria-sort`) follow WAI-ARIA Authoring Practices.

## 3. Forms, Errors & Screen-Reader Announcements
- Every input has an explicit `<label for="...">` (placeholders are never used as the sole label).
- Validation errors use `aria-invalid="true"` and `aria-describedby` pointing to the inline error message.
- Upload errors, failed AI jobs, and authentication errors announce via `aria-live="assertive"` (`role="alert"`); status transitions (`SCR-08`, Toast) use `aria-live="polite"`.
- Icon-only buttons require a descriptive `aria-label` and visible `Tooltip`.

## 4. Motion & Readability
- Respect `@media (prefers-reduced-motion: reduce)` by disabling skeleton pulse animations and drawer slide transitions.
- Semantic heading hierarchy (`H1` once per page, `H2` sections, `H3` subsections) without skipping levels.
