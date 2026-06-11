---
id: "7.2"
epic: epic-07
title: Report API + Markdown/PDF export
status: done
depends: ["7.1"]
---

# Story 7.2 — Report API + Markdown/PDF export

As a user, I generate a report from the UI and download it as `.md` or `.pdf`.

## Acceptance criteria
- [x] `POST /api/report` `{topic, folder_slugs, date_range?, themes?}` → `{report_md, report_path, report_id}`; report saved under `processed/reports/<timestamp>-<topic-slug>.md`.
- [x] `GET /api/reports` lists saved reports; `GET /api/reports/{id}?format=md|pdf` downloads.
- [x] PDF via weasyprint when importable (Docker has system libs); otherwise 501 with message "PDF export available in Docker deployment" — `.md` always works.
- [x] Chat export reuses the same exporter: `POST /api/export/chat` (messages → md/pdf).

## Tasks
- [x] `routers/reports.py` + storage/list/download
- [x] Markdown→PDF renderer (optional import)
- [x] Endpoint tests (md path)
