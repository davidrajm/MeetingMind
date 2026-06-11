---
id: "3.2"
epic: epic-03
title: Hash registry & batch ingestion CLI
status: done
depends: ["3.1"]
---

# Story 3.2 — Hash registry & batch ingestion CLI

As an operator, I run `python ingest.py batch` to process everything new under `raw-data/`,
idempotently.

## Acceptance criteria
- [x] `raw-data/registry.json` maps `file_hash → {source, md_path, processed_at, status}`.
- [x] Unchanged file (same hash) → skipped. Changed file (new hash at same path) → re-converted, `.md` overwritten, old hash retired, event logged.
- [x] `ingest.py batch` walks `raw-data/<slug>/`, converts pending files, then runs metadata extraction and indexing for each (full pipeline once stories 4.x/5.x land — pipeline steps are pluggable callables until then).
- [x] Crash-safe: registry written atomically after each file, so restart resumes from the next unprocessed file (PRD §12 Reliability).
- [x] Unsupported files in the tree log a warning, never crash the run.

## Tasks
- [x] Registry load/save (atomic), update semantics
- [x] `ingest.py` CLI (argparse: `batch`, `watch` stub)
- [x] Pipeline orchestrator `services/pipeline.py: process_file(src, slug)`
- [x] Test: double-run no-op; modify file → reprocess
