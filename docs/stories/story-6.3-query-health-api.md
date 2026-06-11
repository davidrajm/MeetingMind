---
id: "6.3"
epic: epic-06
title: Query API + health endpoint
status: todo
depends: ["5.5", "6.1"]
---

# Story 6.3 — Query API + health endpoint

As a user/operator, I query the corpus over HTTP and can check system health.

## Acceptance criteria
- [ ] `POST /api/query` `{question, folder_slugs, filters?: {date_from, date_to, themes}, top_k?}` → `{answer, sources, warnings}` matching PRD §9.4; latency logged.
- [ ] Empty folder selection → 422; unknown slug → 404; `IndexModelMismatch` → 409 with `rebuild_required: true`.
- [ ] `GET /api/health` → `{status, version, index: {chunks, documents, embedding_model}, last_ingestion_at}`.
- [ ] CORS configured for the dev frontend origin.

## Tasks
- [ ] `routers/query.py` request/response models
- [ ] Health stats from Chroma + registry
- [ ] Endpoint tests incl. error paths
