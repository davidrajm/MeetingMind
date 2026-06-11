---
id: "4.2"
epic: epic-04
title: Theme detection from taxonomy
status: todo
depends: ["4.1"]
---

# Story 4.2 — Theme detection from taxonomy

As a user, I tune theme keywords in settings and tagging follows — no code changes.

## Acceptance criteria
- [ ] `settings.yaml` holds `themes: {sustainability: [keyword, ...], accreditation: [...], ...}` for the 8 PRD defaults, each with sensible seed keywords (e.g. sustainability: carbon, green, energy, SDG, environment…).
- [ ] `detect_themes(md_text) -> list[str]` matches case-insensitively on word boundaries across body text; a theme tags a doc when ≥2 distinct keyword hits (threshold configurable).
- [ ] Editing the taxonomy via `POST /api/settings` changes results of the next extraction run.
- [ ] Detected themes flow into the sidecar JSON and into per-chunk metadata (story 5.3).

## Tasks
- [ ] Default taxonomy in settings.yaml
- [ ] Matcher with threshold config
- [ ] Unit test incl. taxonomy-edit behaviour
