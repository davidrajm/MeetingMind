---
id: "9.3"
epic: epic-09
title: Production overrides + env examples
status: done
depends: ["9.1", "9.2"]
---

# Story 9.3 — Production overrides + env examples

## Acceptance criteria
- [x] `docker-compose.prod.yml`: restart policies, resource limits, json-file log rotation; `docker-compose.override.yml` for dev (bind mounts, reload).
- [x] `.env.example` complete: `MEETINGMIND_SECRET_KEY` + optional `MEETINGMIND_LLM_API_KEY` etc., with comments; secret-key backup warning.
- [x] Volume backup/restore procedure documented (docs/operations.md): raw-data, processed, vector-store, config.
- [x] No secret present in any image layer or compose file (spot-check documented).

## Tasks
- [x] prod + dev override files
- [x] .env.example + operations doc
