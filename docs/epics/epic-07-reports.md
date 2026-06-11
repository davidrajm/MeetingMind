---
id: epic-07
title: Findings Report Generator
status: todo
prd_refs: ["§9.3 Findings Report", "Sprint 11"]
---

# Epic 7 — Findings Report Generator

## Goal
From a topic + folder/date/theme scope, retrieve all relevant passages and synthesise a structured
report (Executive Summary, Detailed Findings, Timeline of Discussions, Recurring Points, Gaps &
Unanswered Items), each point cited. Saved to `processed/reports/` and downloadable as `.md` or
`.pdf`. Without an LLM configured, the report is assembled extractively (grouped, dated excerpts)
so the feature still works end-to-end.

## Stories
| Story | Title |
|-------|-------|
| [7.1](../stories/story-7.1-report-builder.md) | Findings report builder service |
| [7.2](../stories/story-7.2-report-export.md) | Report API + Markdown/PDF export |

## Definition of done
- `POST /api/report` produces a saved `.md` containing the five PRD sections with citations.
- PDF export works in Docker (weasyprint); degrades gracefully locally if libs are missing.
