---
id: "9.2"
epic: epic-09
title: Frontend Docker image + nginx proxy
status: todo
depends: ["8.1", "9.1"]
---

# Story 9.2 — Frontend Docker image + nginx proxy

## Acceptance criteria
- [ ] `app/frontend/Dockerfile`: node:20-alpine build stage → nginx:alpine serve stage.
- [ ] `nginx.conf`: SPA fallback to index.html; `/api` proxied to `backend:8000`; gzip on.
- [ ] Compose `frontend` service on :3000 depends_on backend.
- [ ] Full app usable at `http://localhost:3000` inside the stack.

## Tasks
- [ ] Multi-stage Dockerfile + nginx.conf
- [ ] Compose wiring + verify end-to-end in containers
