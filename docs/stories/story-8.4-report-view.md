---
id: "8.4"
epic: epic-08
title: Findings report view
status: done
depends: ["8.1", "7.2"]
---

# Story 8.4 — Findings report view

As a user, I generate, preview and download findings reports.

## Acceptance criteria
- [x] Form: topic (free text), folder multi-select, optional date range and themes; "Generate" with progress state.
- [x] Rendered Markdown preview of the generated report (all five sections, citations visible).
- [x] Download buttons: `.md` always; `.pdf` shown but explains availability if backend returns 501.
- [x] Past reports list (from `GET /api/reports`) with re-download.

## Tasks
- [x] ReportForm + generation flow
- [x] Markdown renderer for preview
- [x] Reports history list
