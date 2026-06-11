---
id: "8.1"
epic: epic-08
title: Frontend app shell (Vite + React + Tailwind)
status: todo
depends: []
---

# Story 8.1 — Frontend app shell

As a user, I open one SPA with navigation between Folders, Chat, Reports and Settings.

## Acceptance criteria
- [ ] Vite + React + Tailwind project under `app/frontend/`; `npm run dev` proxies `/api` → `http://localhost:8000`; `npm run build` emits `dist/`.
- [ ] Layout: left sidebar nav (Folders / Chat / Reports / Settings) + content area; MeetingMind branding header.
- [ ] `src/lib/api.js` typed-ish fetch client wrapping all backend endpoints with error normalisation.
- [ ] Global toast/error surface for API failures.

## Tasks
- [ ] Scaffold Vite project + Tailwind config
- [ ] Router + layout + nav
- [ ] API client + toasts
- [ ] Verify build
