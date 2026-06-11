---
id: "8.5"
epic: epic-08
title: Settings panel
status: done
depends: ["8.1", "2.2"]
---

# Story 8.5 — Settings panel

As an operator, I configure providers, credentials, search tuning and themes from the UI.

## Acceptance criteria
- [x] Tabs per PRD §10: LLM, Embeddings, Re-ranker, OCR, Search, Themes.
- [x] Secret fields masked with reveal-on-click; saved secrets shown as `configured ✓` without echoing values.
- [x] "Test Connection" per provider tab showing success/latency or error detail.
- [x] Search tab: stage-1 candidates, top-k, similarity threshold, chunk size/overlap, heading-boundary toggle.
- [x] Themes tab: add/remove themes and keywords (editable taxonomy), saved via settings API.
- [x] Changing embedding provider/model triggers the PRD confirmation: "Changing embedding provider requires re-indexing all documents. Proceed?"

## Tasks
- [x] Tabbed form components bound to GET/POST /api/settings
- [x] Test-connection buttons + status chips
- [x] Theme taxonomy editor
- [x] Re-index confirmation flow
