---
id: "4.1"
epic: epic-04
title: Heuristic metadata extraction
status: done
depends: ["3.1"]
---

# Story 4.1 — Heuristic metadata extraction

As the pipeline, I parse meeting_date, meeting_title, venue, attendees, agenda_items and
action_items out of converted Markdown using deterministic heuristics.

## Acceptance criteria
- [x] `services/metadata_extraction.py: extract(md_text, front_matter) -> MeetingMetadata` (pydantic model per PRD §7 schema).
- [x] Date parsing covers common formats (`12 March 2025`, `2025-03-12`, `12/03/2025`, `March 12, 2025`); searches title, first heading, first 30 lines; falls back to doc_last_modified with `date_confidence: low`.
- [x] Title from first H1/H2 or filename fallback.
- [x] Agenda items from numbered/bulleted lists under headings matching `agenda|items? for discussion`, else top-level H2/H3 headings.
- [x] Attendees parsed from `present|attendees|members present` sections; action items from `action|resolution|decision` sections with owner capture (`— <name>` / `(owner: …)` patterns).
- [x] All fields except meeting_date/title/agenda_items optional; extraction never throws on weird input.

## Tasks
- [x] MeetingMetadata pydantic model
- [x] Date/title/agenda/attendee/action extractors
- [x] Unit tests on three fixture minute styles (structured, semi, messy)
