# MeetingMind Backend (FastAPI)

Run from this directory: `uvicorn main:app --reload --port 8000` (Swagger at `/docs`).
CLI: `python ingest.py batch|watch`.

## Layout

| Path | Role |
|---|---|
| `core/` | `config.py` (typed settings.yaml loader) · `paths.py` (data dirs) · `logging.py` (JSON logs) |
| `routers/` | `folders` · `upload` · `query` · `reports` · `settings` — the PRD §9.4 API |
| `services/ingestion.py` | MarkItDown conversion + YAML front-matter (Module 1) |
| `services/pipeline.py` | convert → extract → index orchestration + status registry |
| `services/registry.py` | `raw-data/registry.json`, keyed `folder:sha256` |
| `services/metadata_extraction.py` | heuristic date/title/agenda/attendee/action + themes (Module 2) |
| `services/sidecar.py` | sidecar JSON writer + LLM-extraction fallback hook |
| `services/chunking.py` | heading-aware 512/64-token chunker |
| `services/embeddings.py` | provider abstraction (sentence-transformers default) |
| `services/indexing.py` | ChromaDB upsert/delete/rebuild, model-mismatch guard (Module 3) |
| `services/reranker.py` · `retrieval.py` | two-stage depth semantic search |
| `services/llm.py` · `answer.py` | LLM providers + cited answers (extractive fallback) |
| `services/report.py` | findings report builder + md→pdf |
| `services/credential_store.py` | AES-encrypted secrets (Module 5) |

## Environment

`MEETINGMIND_SECRET_KEY` (required) · `MEETINGMIND_DATA_DIR` (default
`<repo>/data-local`, `/data` in Docker) · `CHROMA_HOST`/`CHROMA_PORT`
(unset → embedded PersistentClient) · `MEETINGMIND_*_API_KEY` overrides.
