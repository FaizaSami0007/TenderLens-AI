# Frontend

Planned stack: React + TypeScript + Vite, Tailwind CSS and shadcn/ui.

## Planned structure
```text
src/
  app/
  components/
    layout/
    common/
    forms/
    data-display/
  features/
    auth/
    dashboard/
    company/
    tenders/
    requirements/
    compliance/
    assistant/
    bid-workspace/
    reports/
  hooks/
  lib/
  services/
  styles/
  types/
```

Implementation notes:
- Use accessible semantic components and visible focus states.
- Keep API calls in service modules.
- Add loading, empty, error and success states.
- Do not store provider API keys in frontend environment variables.
