---
id: epic-08
title: Frontend Web App (Module 4 — React)
status: todo
prd_refs: ["§9.1–9.3 Web App", "Sprints 5, 10–12"]
---

# Epic 8 — Frontend Web App

## Goal
React + Tailwind SPA with four views: Folder Manager (create/delete folders, drag-drop upload,
document list with indexing status, knowledge-check card), Chat (multi-folder selector, message
thread with `[n]` citation markers, right-hand citation panel, date/theme filters, export),
Findings Report (generate/preview/download), and Settings (tabbed providers, masked keys,
test connection, theme taxonomy editor).

## Stories
| Story | Title |
|-------|-------|
| [8.1](../stories/story-8.1-app-shell.md) | App shell (Vite + React + Tailwind, routing, API client) |
| [8.2](../stories/story-8.2-folder-manager.md) | Folder Manager view |
| [8.3](../stories/story-8.3-chat-citations.md) | Chat view + citation panel |
| [8.4](../stories/story-8.4-report-view.md) | Findings report view |
| [8.5](../stories/story-8.5-settings-panel.md) | Settings panel |

## Definition of done
- `npm run build` succeeds; dev proxy reaches the backend at `/api`.
- Full user journey clickable: create folder → upload → watch status → chat with citations →
  generate report → adjust settings.
