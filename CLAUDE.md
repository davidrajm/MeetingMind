# MeetingMind RAG

Meeting-minutes intelligence platform (RAG over .docx/.pdf/.pptx) per [prd.md](prd.md).
Stack: FastAPI + React/Tailwind + ChromaDB + sentence-transformers, Docker Compose.

## Resume protocol (IMPORTANT)

Implementation is tracked story-by-story so work can resume after any interruption:

1. Read `docs/PROGRESS.md` — the status board is the source of truth.
2. Pick the first `todo` story whose `depends` are all `done` (story files in `docs/stories/`).
3. Mark it `in-progress`, implement its task checklist, verify acceptance criteria.
4. Mark it `done` (story frontmatter + PROGRESS.md table) and commit: `story X.Y: <title>`.

`git log --oneline` mirrors completed stories.

## Key decisions (confirmed with owner, 2026-06-11)

- Default LLM provider is **none** → extractive answer fallback; Anthropic/OpenAI/Ollama wired via Settings panel.
- Embeddings/re-ranker: local `all-MiniLM-L6-v2` + `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- Local dev uses Python 3.14 venv at `.venv/`; Docker pins python:3.11-slim.
- Local data root is `./data-local/` (override `MEETINGMIND_DATA_DIR`); `/data` in containers.

## Commands

```bash
source .venv/bin/activate
cd app/backend && uvicorn main:app --reload --port 8000   # API
python app/backend/ingest.py batch|watch                  # ingestion
cd app/frontend && npm run dev                            # UI (proxies /api)
docker compose up --build -d                              # full stack
python scripts/smoke_test.py                              # e2e check
```

Backend imports are rooted at `app/backend` (run uvicorn/ingest from that directory).
