---
id: "3.3"
epic: epic-03
title: File-watcher daemon
status: todo
depends: ["3.2"]
---

# Story 3.3 — File-watcher daemon

As a user, I drop a file into `raw-data/<folder-slug>/` and it is indexed within 60 seconds
without my touching the UI.

## Acceptance criteria
- [ ] `ingest.py watch` runs a `watchdog` observer on `raw-data/`, debouncing partial writes (process on file-stable, e.g. size unchanged for 2s or on-close events).
- [ ] New/modified supported files flow through the same `process_file` pipeline as batch.
- [ ] Files present before startup but missing from the registry are processed on launch (catch-up pass).
- [ ] Daemon survives individual file failures (error logged, status recorded in registry, loop continues).
- [ ] Clean shutdown on SIGINT/SIGTERM.

## Tasks
- [ ] Watchdog handler + debounce
- [ ] Startup catch-up pass (reuses batch logic)
- [ ] Signal handling
- [ ] Manual test: drop fixture while watching, verify md+index
