---
id: "1.1"
epic: epic-01
title: Project scaffold, config schema & logging
status: todo
depends: []
---

# Story 1.1 — Project scaffold, config schema & logging

As a developer, I need the PRD §5 directory tree, a typed config loader, and structured logging
so every later story builds on the same foundations.

## Acceptance criteria
- [ ] Directory tree exists: `app/backend/{routers,services,core}`, `app/frontend`, `config/`, `docs/`, `scripts/`; runtime dirs (`raw-data/`, `processed/`, `vector-store/`, `logs/`) are created on demand by code, not committed.
- [ ] `config/settings.yaml` ships defaults for: chunking (512/64/heading-boundary), retrieval (stage1=20, top_k=5, threshold), provider types/models (LLM=none by default, embeddings=sentence-transformers MiniLM, reranker=local ms-marco), theme taxonomy (8 PRD defaults), log level.
- [ ] `core/config.py` exposes `get_settings()` (pydantic models, cached, reload-able) and `save_settings()` writing YAML back.
- [ ] `core/paths.py` centralises all data paths, honouring `MEETINGMIND_DATA_DIR` (default `./data-local` for dev, `/data` in Docker).
- [ ] `core/logging.py` emits structured JSON lines (`ts`, `level`, `event`, fields) to stdout + rotating file in `logs/`.
- [ ] `.env.example` documents `MEETINGMIND_SECRET_KEY` and optional credential overrides.

## Tasks
- [ ] Create tree + `__init__.py` files; `.gitkeep` where needed
- [ ] Write `settings.yaml` defaults + pydantic schema in `core/config.py`
- [ ] Write `core/paths.py`, `core/logging.py`
- [ ] Write `.env.example`
- [ ] Smoke: `python -c "from core.config import get_settings; print(get_settings())"`
