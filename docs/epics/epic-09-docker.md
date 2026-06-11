---
id: epic-09
title: Containerisation — Docker Compose
status: todo
prd_refs: ["§11 Containerisation", "Sprint 13"]
---

# Epic 9 — Containerisation

## Goal
`docker compose up --build -d` starts frontend (nginx-served React, proxying `/api`), backend
(FastAPI), worker (`python ingest.py watch`), and vectordb (ChromaDB server) with named volumes
`raw-data`, `processed`, `vector-store`, `config`, `logs`. Secrets only via `.env` /
environment — never baked into images.

## Stories
| Story | Title |
|-------|-------|
| [9.1](../stories/story-9.1-backend-compose.md) | Backend & worker Docker images + compose |
| [9.2](../stories/story-9.2-frontend-nginx.md) | Frontend Docker image + nginx proxy |
| [9.3](../stories/story-9.3-prod-overrides.md) | Production overrides + env examples |

## Definition of done
- Fresh clone + `cp .env.example .env` + `docker compose up --build -d` yields a working app on :3000.
- Data survives `docker compose down` / `up` (volume persistence).
