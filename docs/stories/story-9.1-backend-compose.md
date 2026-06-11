---
id: "9.1"
epic: epic-09
title: Backend & worker Docker images + compose
status: todo
depends: ["6.3", "3.3"]
---

# Story 9.1 — Backend & worker Docker images + compose

## Acceptance criteria
- [ ] `app/backend/Dockerfile` (python:3.11-slim): system deps for weasyprint, requirements layer-cached, non-root user, `uvicorn main:app`.
- [ ] `docker-compose.yml` per PRD §11: backend (:8000), worker (`python ingest.py watch`), vectordb (chromadb server) with named volumes raw-data/processed/config/logs/vector-store; `CHROMA_HOST=vectordb` wired; `env_file: .env`.
- [ ] Model cache volume so sentence-transformers downloads survive container rebuilds.
- [ ] `docker compose up -d backend worker vectordb` healthy; `/api/health` OK from host.

## Tasks
- [ ] Dockerfile + .dockerignore + requirements.txt freeze
- [ ] compose services + volumes + healthchecks
- [ ] Verify stack boots and indexes a dropped file
