# Phase 14C.1C.2 — Open Risks

1. **Single-Session Refresh Rotation:** Because `User.token_version` is per-user, refreshing or logging out on one browser tab/device invalidates prior tokens for that user (acceptable for single-user academic pilot; multi-device sessions would require a dedicated `refresh_sessions` table in a future phase).
2. **`cloudflared` Not Yet Installed & Tunnel Not Started:** Awaiting explicit owner approval before installing `cloudflared`, updating local `backend/.env` to `APP_ENV=production`, and starting the Quick Tunnel.
3. **Ephemeral Tunnel URL:** Restarting `cloudflared` changes the `trycloudflare.com` URL and requires updating `VITE_API_BASE_URL` on Vercel.
