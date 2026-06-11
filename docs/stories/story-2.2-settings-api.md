---
id: "2.2"
epic: epic-02
title: Settings service & API endpoints
status: done
depends: ["2.1"]
---

# Story 2.2 — Settings service & API endpoints

As a user, I manage every provider credential and tuning knob from the app, never code.

## Acceptance criteria
- [x] `GET /api/settings` returns non-secret config plus secret *names* with masked values (`"sk-•••"` style) and a `configured: bool` per provider.
- [x] `POST /api/settings` accepts partial updates; non-secrets → `settings.yaml`, secrets → encrypted store; takes effect without restart (config cache invalidated).
- [x] `POST /api/settings/test-connection` with `{provider_group}` runs a real probe (LLM ping / embedding of "test" / reranker score / OCR noop) and returns `{ok, latency_ms, detail}`.
- [x] Changing embedding provider/model returns `requires_reindex: true` flag in the response (UI uses it for the PRD §10 prompt).

## Tasks
- [x] Pydantic request/response models (secrets write-only)
- [x] `routers/settings.py` wired into FastAPI app
- [x] Test-connection probes per provider group
- [x] httpx-based endpoint tests
