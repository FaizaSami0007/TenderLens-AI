# Frontend Foundation (`Phase 5`)

## 1. Architecture & Directory Deviation
The starter repository established `frontend/` (rather than `apps/web/`). Per Phase 5 audit rules, implementation was placed in `frontend/` while preserving all existing `.gitkeep` folders (`D-017`).

```text
frontend/
  src/
    app/            # App.tsx, router.tsx (route guards + module placeholders)
    components/
      ui/           # Button, Input, Textarea, Label, Card, Alert, Badge, Skeleton, EmptyState
      layout/       # AppShell (248px/64px sidebar, mobile drawer, 56px header, skip link)
    features/
      auth/         # LoginPage, RegisterPage
      dashboard/    # DashboardPage (honest onboarding & empty states)
      company/      # CompanyProfilePage (GET/PUT /api/v1/company/profile)
      settings/     # SettingsPage, HelpPage, ModulePlaceholderPage, NotFoundPage
    lib/
      api/client.ts # Centralized fetch client (/api/v1, Bearer, credentials: include)
      auth/         # AuthProvider & useAuth (in-memory token storage)
      utils.ts      # cn() Tailwind merge helper
    routes/         # ProtectedRoute, PublicOnlyRoute
    styles/         # index.css (CSS variables, focus rings, reduced-motion)
    types/          # api.ts (matching backend Pydantic schemas)
    test/           # Vitest + RTL suite
```

## 2. Design Tokens & Accessibility
- **Colors (`tailwind.config.js` + `src/styles/index.css`):** Navy `#172B4D`, Teal `#168C85` (hover `#11706A`), Canvas `#F5F7FA`, Surface `#FFFFFF`, Border `#E4E7EC`, Text `#243247`, Muted `#667085`, Warning `#D69E36`, Error `#D9534F`, Info `#2563EB`.
- **Typography:** `Inter` + `JetBrains Mono`.
- **Accessibility:** Skip-to-content link, `:focus-visible` outline, `aria-invalid`, `aria-busy`, `role="alert"` / `role="status"`, non-color status badges with Lucide icons, `prefers-reduced-motion` support.

## 3. Authentication & API Integration
- Connects to `/api/v1/auth/{register,login,logout,me}` and `/api/v1/company/profile`.
- Access tokens are stored **strictly in memory** (never `localStorage`).
- **Limitation (`D-018`):** Because `/api/v1/auth/refresh` is deferred in Phase 4, reloading the browser tab clears the in-memory token and requires re-authentication; expired tokens trigger a clear session-expired notice on `/login`.

## 4. Local Development
```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```
