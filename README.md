# MeetingMind RAG

**Meeting Minutes Intelligence Platform** — upload institutional meeting minutes
(`.docx`, `.pdf`, `.pptx`), organise them into Knowledge Folders, and query them in
natural language with full source citations and depth semantic search
(bi-encoder retrieval + cross-encoder re-ranking). Generates shareable findings
reports. Built per [prd.md](prd.md) v2.0.

```
.docx/.pdf/.pptx ─▶ MarkItDown ─▶ enriched .md ─▶ metadata sidecar ─▶ chunks
                                                                        │
       Chat UI ◀─ citations ◀─ cross-encoder rerank ◀─ ChromaDB ◀─ embeddings
```

## Quickstart — Docker (recommended)

```bash
cp .env.example .env       # set MEETINGMIND_SECRET_KEY (and back it up!)
docker compose up --build -d
open http://localhost:3000
```

Services: `frontend` (nginx, :3000), `backend` (FastAPI, :8000), `worker`
(file watcher), `vectordb` (ChromaDB). First startup downloads the embedding
and re-ranker models (~200 MB) into the `model-cache` volume.

Production: `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d`.
See [docs/operations.md](docs/operations.md) for backups and key recovery.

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

## The flagship use-case

1. **Folders** → create *“IQAC Minutes 2025”* → drag in three years of minutes.
2. Wait for status chips to turn **Indexed** (seconds per document).
3. **Chat** → select the folders → ask
   *“What has been discussed regarding sustainability goals?”*
   → consolidated answer with `[n]` citations (file, meeting date, section,
   page/slide) even where the minutes say “carbon footprint reduction”
   instead of “sustainability”.
4. **Reports** → same topic → download a structured findings report
   (Executive Summary · Detailed Findings · Timeline · Recurring Points ·
   Gaps & Unanswered Items) as `.md`/`.pdf`.

## Configuration

Everything is managed in **Settings** (no code changes, no restarts):

| Tab | What you set |
|---|---|
| LLM | `none` (default, extractive answers) / Anthropic / OpenAI / Azure / Ollama / custom + API key |
| Embeddings | local sentence-transformers (default) / OpenAI / Cohere / custom — changing prompts a re-index |
| Re-ranker | local cross-encoder (default) / Cohere / off |
| OCR | provider for scanned PDFs (off by default; such PDFs are flagged `needs_ocr`) |
| Search | stage-1 candidates, top-k, threshold, chunk size/overlap |
| Themes | editable keyword taxonomy that drives theme tags |

Secrets are AES-encrypted at rest in `config/.secrets.enc` (key =
`MEETINGMIND_SECRET_KEY`); env vars like `MEETINGMIND_LLM_API_KEY` override
the store for CI/K8s. **Privacy:** with the default local models and LLM set
to `none` (or Ollama), no data leaves the machine.

## Repository layout

```
app/backend/    FastAPI app, ingestion pipeline, RAG services (see its README)
app/frontend/   React + Tailwind SPA (see its README)
config/         settings.yaml defaults (no secrets committed)
docs/           epics, stories, PROGRESS.md (implementation tracker), operations
scripts/        make_fixtures.py · smoke_test.py · mark_story.py
prd.md          product requirements document
```

## Troubleshooting

- **Scanned PDF gives empty content** — it has no text layer; configure an OCR
  provider in Settings, or re-export the PDF with text. The document card shows ⚠.
- **“Index was built with … rebuild required” (HTTP 409)** — you changed the
  embedding model; accept the re-index prompt in Settings or
  `POST /api/settings/rebuild-index`.
- **First query is slow** — one-time model load/download; warm queries run in
  well under a second on the fixture corpus (PRD target < 8 s).
- **Lost `MEETINGMIND_SECRET_KEY`** — app still runs; stored API keys become
  unreadable and must be re-entered in Settings (a warning is logged).
- **PDF export returns 501 locally** — weasyprint system libs are bundled only
  in the Docker image; `.md` export always works.
