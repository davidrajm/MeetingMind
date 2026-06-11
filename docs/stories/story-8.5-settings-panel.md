---
id: "8.5"
epic: epic-08
title: Settings panel
status: todo
depends: ["8.1", "2.2"]
---

# Story 8.5 — Settings panel

As an operator, I configure providers, credentials, search tuning and themes from the UI.

## Acceptance criteria
- [ ] Tabs per PRD §10: LLM, Embeddings, Re-ranker, OCR, Search, Themes.
- [ ] Secret fields masked with reveal-on-click; saved secrets shown as `configured ✓` without echoing values.
- [ ] "Test Connection" per provider tab showing success/latency or error detail.
- [ ] Search tab: stage-1 candidates, top-k, similarity threshold, chunk size/overlap, heading-boundary toggle.
- [ ] Themes tab: add/remove themes and keywords (editable taxonomy), saved via settings API.
- [ ] Changing embedding provider/model triggers the PRD confirmation: "Changing embedding provider requires re-indexing all documents. Proceed?"

## Tasks
- [ ] Tabbed form components bound to GET/POST /api/settings
- [ ] Test-connection buttons + status chips
- [ ] Theme taxonomy editor
- [ ] Re-index confirmation flow
