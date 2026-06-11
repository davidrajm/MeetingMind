---
id: "10.1"
epic: epic-10
title: E2E smoke test with fixtures
status: todo
depends: ["6.2", "6.3", "7.2"]
---

# Story 10.1 — E2E smoke test with fixtures

## Acceptance criteria
- [ ] `scripts/make_fixtures.py` generates realistic meeting-minutes fixtures: 2 .docx, 1 .pdf, 1 .pptx (python-docx, fpdf/reportlab or md→pdf, python-pptx) covering sustainability and accreditation topics across different dates.
- [ ] `scripts/smoke_test.py` against a running backend: create folder → upload fixtures → wait for Indexed → query "What has been discussed regarding sustainability goals?" → assert sources cite ≥2 documents with dates/sections → generate report → assert five sections present → cleanup. Exits non-zero on any failure.
- [ ] Query latency printed (PRD target < 8s after model warm-up).

## Tasks
- [ ] Fixture generator
- [ ] Smoke script with assertions
- [ ] Run + record results in PROGRESS.md
