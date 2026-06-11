---
id: "7.1"
epic: epic-07
title: Findings report builder service
status: done
depends: ["5.4", "5.5"]
---

# Story 7.1 — Findings report builder service

As a stakeholder, I get a structured written findings report on any topic across selected folders.

## Acceptance criteria
- [x] `services/report.py: build_report(topic, folder_slugs, date_range?, themes?) -> ReportResult` retrieving a wide passage set (stage1 expanded, e.g. 50 candidates, reranked top ~20).
- [x] Report sections per PRD §9.3: Executive Summary, Detailed Findings (grouped by theme/agenda item, every point cited), Timeline of Discussions (chronological by meeting_date), Recurring Points (topics in ≥3 meetings), Gaps & Unanswered Items.
- [x] With LLM: sections synthesised via structured prompt with numbered passages. Without LLM: extractive assembly — timeline and grouping computed from metadata, summary lists top passages, gaps section notes "requires LLM" only if not derivable.
- [x] Citations rendered as `[n]` with a Sources appendix (file, date, section, page/slide).

## Tasks
- [x] Wide retrieval + grouping utilities (by theme, by date, recurrence count)
- [x] LLM prompt + extractive renderer (shared Markdown template)
- [x] Unit test on indexed fixtures (no-LLM path)
