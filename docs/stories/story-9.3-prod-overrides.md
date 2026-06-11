---
id: "9.3"
epic: epic-09
title: Production overrides + env examples
status: todo
depends: ["9.1", "9.2"]
---

# Story 9.3 — Production overrides + env examples

## Acceptance criteria
- [ ] `docker-compose.prod.yml`: restart policies, resource limits, json-file log rotation; `docker-compose.override.yml` for dev (bind mounts, reload).
- [ ] `.env.example` complete: `MEETINGMIND_SECRET_KEY` + optional `MEETINGMIND_LLM_API_KEY` etc., with comments; secret-key backup warning.
- [ ] Volume backup/restore procedure documented (docs/operations.md): raw-data, processed, vector-store, config.
- [ ] No secret present in any image layer or compose file (spot-check documented).

## Tasks
- [ ] prod + dev override files
- [ ] .env.example + operations doc
