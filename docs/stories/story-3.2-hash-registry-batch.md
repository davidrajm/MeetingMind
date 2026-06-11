---
id: "3.2"
epic: epic-03
title: Hash registry & batch ingestion CLI
status: todo
depends: ["3.1"]
---

# Story 3.2 — Hash registry & batch ingestion CLI

As an operator, I run `python ingest.py batch` to process everything new under `raw-data/`,
idempotently.

## Acceptance criteria
- [ ] `raw-data/registry.json` maps `file_hash → {source, md_path, processed_at, status}`.
- [ ] Unchanged file (same hash) → skipped. Changed file (new hash at same path) → re-converted, `.md` overwritten, old hash retired, event logged.
- [ ] `ingest.py batch` walks `raw-data/<slug>/`, converts pending files, then runs metadata extraction and indexing for each (full pipeline once stories 4.x/5.x land — pipeline steps are pluggable callables until then).
- [ ] Crash-safe: registry written atomically after each file, so restart resumes from the next unprocessed file (PRD §12 Reliability).
- [ ] Unsupported files in the tree log a warning, never crash the run.

## Tasks
- [ ] Registry load/save (atomic), update semantics
- [ ] `ingest.py` CLI (argparse: `batch`, `watch` stub)
- [ ] Pipeline orchestrator `services/pipeline.py: process_file(src, slug)`
- [ ] Test: double-run no-op; modify file → reprocess
