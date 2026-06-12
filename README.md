# MeetingMind RAG

> **Ask your meeting minutes anything.** Upload `.docx` / `.pdf` / `.pptx`
> institutional meeting minutes, organise them into Knowledge Folders, and get
> consolidated, *source-cited* answers to natural-language questions — plus
> shareable findings reports. Self-hosted, privacy-first, open source (MIT).

Built for the very real problem of institutional memory: decisions and
discussions buried across years of meeting documents that nobody can search
meaningfully. MeetingMind makes questions like *"What has been discussed
regarding sustainability goals over the last three years?"* answerable in
seconds — with the exact file, meeting date, section, and page/slide for every
claim.

```
.docx/.pdf/.pptx ─▶ MarkItDown ─▶ enriched .md ─▶ metadata sidecar ─▶ chunks
                                                                        │
       Chat UI ◀─ citations ◀─ cross-encoder rerank ◀─ ChromaDB ◀─ embeddings
```

## Features

- **Knowledge Folders** — drag-and-drop upload or a watched drop-folder;
  automatic conversion, metadata extraction (date, agenda, attendees, action
  items), theme tagging, and indexing with live status.
- **Depth semantic search** — two-stage retrieval (bi-encoder dense search +
  cross-encoder re-ranking) finds *"carbon footprint reduction"* when you ask
  about *"sustainability goals"*.
- **Citations you can verify** — every answer carries `[n]` markers linked to
  source cards: file, meeting date & title, section, page/slide, excerpt.
- **Live activity stream** — the chat shows the model in use, retrieval
  stages, and intermediate candidates as they happen.
- **Findings reports** — one click turns any topic into a structured report
  (Executive Summary · Detailed Findings · Timeline · Recurring Points ·
  Gaps & Unanswered Items), exportable as Markdown or PDF.
- **Bring your own LLM** — Anthropic, OpenAI, Azure, Kimi, Kimchi, Ollama, or
  any OpenAI-compatible endpoint, configured in-app with encrypted credential
  storage. Works without any LLM too (extractive answers).
- **Privacy-first** — runs entirely on your machine; with local models and no
  LLM (or Ollama), nothing ever leaves it.

## Quickstart — Docker (recommended)

Requires Docker (Desktop or Engine + Compose v2).

```bash
git clone https://github.com/davidrajm/MeetingMind.git
cd MeetingMind
cp .env.example .env          # set MEETINGMIND_SECRET_KEY — and back it up!
docker compose up --build -d
open http://localhost:3000
```

Services: `frontend` (nginx, :3000) · `backend` (FastAPI, :8000) · `worker`
(file watcher) · `vectordb` (ChromaDB). First start downloads the local
embedding/re-ranker models (~200 MB) once into a cache volume.

Production: `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d`
— see [docs/operations.md](docs/operations.md) for backups and key recovery.

## Quickstart — local development

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r app/backend/requirements.txt
export MEETINGMIND_SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(32))")

cd app/backend && uvicorn main:app --reload --port 8000   # API + Swagger at /docs
cd app/frontend && npm install && npm run dev             # UI at :5173

python app/backend/ingest.py watch    # optional: watch raw-data/ for drops
python scripts/smoke_test.py          # end-to-end check (generates fixtures)
```

Local data lives in `./data-local/` (override with `MEETINGMIND_DATA_DIR`).

## Try it in 2 minutes

1. **Folders** → create a folder → drop in some meeting minutes.
2. Watch status chips flip to **Indexed** (seconds per document).
3. **Chat** → select the folder → ask a thematic question → click the `[n]`
   citations to see exactly which meeting said what.
4. **Reports** → same topic → download a structured findings report.

No documents handy? `python scripts/make_fixtures.py` generates realistic
sample minutes in `tests/fixtures/`.

## Configuration

Everything is managed in **Settings** — no code edits, no restarts:

| Tab | What you set |
|---|---|
| LLM | provider (`none` default / Anthropic / OpenAI / Azure / Kimi / Kimchi / Ollama / custom), model (picked from the provider's live catalog), API key |
| Embeddings | local sentence-transformers (default) / OpenAI / Cohere / custom — changing prompts a re-index |
| Re-ranker | local cross-encoder (default) / Cohere / off |
| OCR | provider for scanned PDFs (off by default; such PDFs are flagged) |
| Search | stage-1 candidates, top-k, similarity threshold, chunk size/overlap |
| Themes | editable keyword taxonomy driving theme tags |

Secrets are AES-encrypted at rest (`config/.secrets.enc`, key =
`MEETINGMIND_SECRET_KEY`); environment variables like
`MEETINGMIND_LLM_API_KEY` override the store for CI/Kubernetes.

## Architecture & docs

| | |
|---|---|
| [prd.md](prd.md) | Full product requirements document (v2.0) |
| [docs/epics/](docs/epics/) · [docs/stories/](docs/stories/) | Implementation plan as epics & stories with acceptance criteria |
| [docs/PROGRESS.md](docs/PROGRESS.md) | Story-by-story implementation tracker |
| [docs/operations.md](docs/operations.md) | Backups, volumes, key recovery |
| [app/backend/README.md](app/backend/README.md) | Backend module map |
| [app/frontend/README.md](app/frontend/README.md) | Frontend structure |

Stack: Python 3.11 · FastAPI · ChromaDB · sentence-transformers ·
microsoft/markitdown · React + Vite + Tailwind · Docker Compose.

## Contributing & collaboration

Suggestions, issues, and pull requests are very welcome — see
[CONTRIBUTING.md](CONTRIBUTING.md) for conventions and roadmap ideas
(auth/RBAC, token streaming, more formats, multi-tenancy…).

**For collaborative work, institutional pilots, or anything bigger than an
issue: contact the maintainer at <mailme.davidrajm@gmail.com>.**

## Troubleshooting

- **Scanned PDF gives empty content** — no text layer; configure an OCR
  provider in Settings or re-export the PDF. The document card shows ⚠.
- **"Index was built with … rebuild required" (HTTP 409)** — embedding model
  changed; accept the re-index prompt in Settings.
- **First query is slow** — one-time model download/load; warm queries are
  sub-second on small corpora (target < 8 s on 500 docs).
- **Thinking models return empty/odd answers** — raise *Max tokens* in
  Settings → LLM (reasoning consumes budget before the final answer).
- **Lost `MEETINGMIND_SECRET_KEY`** — the app keeps running; re-enter
  credentials in Settings to rebuild the encrypted store.
- **PDF export returns 501 locally** — weasyprint system libs ship in the
  Docker image; `.md` export always works.

## License

[MIT](LICENSE) © 2026 David Raj M
