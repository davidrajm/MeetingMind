---
id: "8.1"
epic: epic-08
title: Frontend app shell (Vite + React + Tailwind)
status: done
depends: []
---

# Story 8.1 — Frontend app shell

As a user, I open one SPA with navigation between Folders, Chat, Reports and Settings.

## Acceptance criteria
- [x] Vite + React + Tailwind project under `app/frontend/`; `npm run dev` proxies `/api` → `http://localhost:8000`; `npm run build` emits `dist/`.
- [x] Layout: left sidebar nav (Folders / Chat / Reports / Settings) + content area; MeetingMind branding header.
- [x] `src/lib/api.js` typed-ish fetch client wrapping all backend endpoints with error normalisation.
- [x] Global toast/error surface for API failures.

## Tasks
- [x] Scaffold Vite project + Tailwind config
- [x] Router + layout + nav
- [x] API client + toasts
- [x] Verify build
