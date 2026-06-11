---
id: "8.4"
epic: epic-08
title: Findings report view
status: todo
depends: ["8.1", "7.2"]
---

# Story 8.4 — Findings report view

As a user, I generate, preview and download findings reports.

## Acceptance criteria
- [ ] Form: topic (free text), folder multi-select, optional date range and themes; "Generate" with progress state.
- [ ] Rendered Markdown preview of the generated report (all five sections, citations visible).
- [ ] Download buttons: `.md` always; `.pdf` shown but explains availability if backend returns 501.
- [ ] Past reports list (from `GET /api/reports`) with re-download.

## Tasks
- [ ] ReportForm + generation flow
- [ ] Markdown renderer for preview
- [ ] Reports history list
