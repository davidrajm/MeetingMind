# Contributing to MeetingMind RAG

Thanks for your interest! This project turns institutional meeting minutes
into a queryable, citable knowledge base — and there's plenty of room to grow
(see [Roadmap ideas](#roadmap-ideas)).

## Ways to contribute

- **Bug reports & feature requests** — open a GitHub Issue with steps to
  reproduce or a clear description of the use-case.
- **Pull requests** — welcome for fixes, providers, and features. For anything
  larger than a small fix, please open an issue first so we can agree on the
  approach.
- **Collaboration / institutional adoption** — if you'd like to collaborate on
  the project, pilot it at your institution, or discuss bigger ideas, contact
  the maintainer directly: **mailme.davidrajm@gmail.com**.

## Development setup

See the [README quickstarts](README.md#quickstart--local-development). The
short version:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r app/backend/requirements.txt
cd app/backend && uvicorn main:app --reload --port 8000
cd app/frontend && npm install && npm run dev
python scripts/smoke_test.py     # must stay green
```

## Project conventions

- The implementation is tracked story-by-story in
  [docs/PROGRESS.md](docs/PROGRESS.md) with epic/story files under `docs/` —
  new features should add a story file describing acceptance criteria.
- One logical change per commit; run `python scripts/smoke_test.py` before
  opening a PR.
- No secrets in code, config defaults, or images — credentials only flow
  through the encrypted store / environment variables.

## Roadmap ideas

- Authentication & role-based access (planned v2.1 in the PRD)
- Token-streaming chat answers
- More ingestion formats (eml, html, audio transcripts)
- Multi-tenant indices
