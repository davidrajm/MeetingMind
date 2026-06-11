---
id: epic-03
title: Document Ingestion & Conversion (Module 1)
status: todo
prd_refs: ["§6 Module 1", "Sprints 3–4"]
---

# Epic 3 — Document Ingestion & Conversion

## Goal
Any `.docx`, `.pdf`, `.pptx` placed in `raw-data/<folder-slug>/` (by upload or by hand) becomes an
enriched Markdown file in `processed/markdown/<folder-slug>/` with full YAML front-matter
(hash, type, page/slide counts, conversion warnings). Conversion is idempotent via a SHA-256
hash registry, re-converts on change, and runs as both a one-shot batch CLI and a watchdog daemon.

## Stories
| Story | Title |
|-------|-------|
| [3.1](../stories/story-3.1-markitdown-conversion.md) | MarkItDown conversion + front-matter enrichment |
| [3.2](../stories/story-3.2-hash-registry-batch.md) | Hash registry & batch ingestion CLI |
| [3.3](../stories/story-3.3-file-watcher.md) | File-watcher daemon |

## Definition of done
- `python ingest.py batch` converts all pending files; second run is a no-op.
- `python ingest.py watch` picks up a newly dropped file within seconds and processes it.
- PPTX slides appear as `## Slide N — <title>` headings; PDFs carry `<!-- page N -->` markers.
- Unsupported file types are logged as warnings and skipped.
