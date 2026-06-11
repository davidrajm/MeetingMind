---
id: epic-04
title: Metadata Extraction & Structuring (Module 2)
status: todo
prd_refs: ["§7 Module 2", "Sprints 6–7"]
---

# Epic 4 — Metadata Extraction & Structuring

## Goal
Each converted Markdown file gains a sidecar JSON in `processed/metadata/<folder-slug>/` with the
PRD §7 schema: meeting_date, meeting_title, venue, attendees, agenda_items, action_items, themes.
Heuristics first (regex/date parsing/heading analysis); a pluggable LLM-extraction hook covers
unstructured documents when a provider is configured. Theme tags come from the editable taxonomy
in `config/settings.yaml`.

## Stories
| Story | Title |
|-------|-------|
| [4.1](../stories/story-4.1-heuristic-extraction.md) | Heuristic metadata extraction |
| [4.2](../stories/story-4.2-theme-detection.md) | Theme detection from taxonomy |
| [4.3](../stories/story-4.3-sidecar-llm-fallback.md) | Sidecar JSON writer + LLM fallback hook |

## Definition of done
- Sidecar JSON validates against the metadata schema; `meeting_date` parsed from realistic minutes.
- Adding a keyword to the taxonomy in settings changes theme tagging without code changes.
- With no LLM configured the pipeline still completes (heuristics only, fields nullable).
