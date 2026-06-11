---
id: "6.2"
epic: epic-06
title: Upload API + processing pipeline trigger
status: todo
depends: ["6.1", "3.2", "4.3", "5.3"]
---

# Story 6.2 — Upload API + processing pipeline trigger

As a user, I upload files through the UI and they are converted, extracted and indexed
automatically.

## Acceptance criteria
- [ ] `POST /api/folders/{slug}/upload` (multipart, multiple files) saves to `raw-data/<slug>/`, validates extension (`.docx/.pdf/.pptx` else 422 with clear message), returns per-file accepted/rejected.
- [ ] Processing runs in FastAPI background tasks via the shared `process_file` pipeline (status transitions Pending → Processing → Indexed/Error visible via folder status endpoint).
- [ ] Duplicate upload (same hash) → reported `skipped: already indexed`.
- [ ] Filename collisions get a numeric suffix; original name preserved in front-matter.

## Tasks
- [ ] Upload router + validation + safe filenames
- [ ] Background-task pipeline trigger + status updates in registry
- [ ] Endpoint test: upload fixture → poll status → Indexed
