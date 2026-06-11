---
id: "4.3"
epic: epic-04
title: Sidecar JSON writer + LLM fallback hook
status: done
depends: ["4.1", "4.2"]
---

# Story 4.3 — Sidecar JSON writer + LLM fallback hook

As the pipeline, I persist extracted metadata as a sidecar JSON and enrich the Markdown
front-matter; when heuristics fail on unstructured docs and an LLM is configured, I fall back
to LLM extraction.

## Acceptance criteria
- [x] Sidecar written to `processed/metadata/<slug>/<doc>.json`, schema-versioned, including original_doc {filename, sha256}, file_type, page/slide counts.
- [x] `.md` front-matter updated with meeting_date, meeting_title, themes (so chunker reads one file).
- [x] Fallback trigger: meeting_date confidence low AND agenda_items empty → if LLM provider configured, call `llm.extract_metadata(md_text)` (structured JSON prompt); else keep heuristics + `extraction_method: heuristic-low-confidence`.
- [x] Pipeline records `extraction_method: heuristic | llm | heuristic-low-confidence`.

## Tasks
- [x] Sidecar writer + front-matter enrichment
- [x] LLM extraction prompt + JSON parsing (provider abstraction from 5.5; stub interface until then)
- [x] Test: sidecar correctness; fallback path with mock LLM
