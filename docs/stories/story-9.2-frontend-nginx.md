---
id: "9.2"
epic: epic-09
title: Frontend Docker image + nginx proxy
status: done
depends: ["8.1", "9.1"]
---

# Story 9.2 — Frontend Docker image + nginx proxy

## Acceptance criteria
- [x] `app/frontend/Dockerfile`: node:20-alpine build stage → nginx:alpine serve stage.
- [x] `nginx.conf`: SPA fallback to index.html; `/api` proxied to `backend:8000`; gzip on.
- [x] Compose `frontend` service on :3000 depends_on backend.
- [x] Full app usable at `http://localhost:3000` inside the stack.

## Tasks
- [x] Multi-stage Dockerfile + nginx.conf
- [x] Compose wiring + verify end-to-end in containers
