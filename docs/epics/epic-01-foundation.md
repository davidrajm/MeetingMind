---
id: epic-01
title: Foundation & Scaffolding
status: todo
prd_refs: ["§5 Folder & File Structure", "§12 NFR", "Sprint 1"]
---

# Epic 1 — Foundation & Scaffolding

## Goal
Stand up the repository skeleton exactly as the PRD §5 directory tree prescribes, with a typed
config loader (`settings.yaml`), structured JSON logging, and shared path constants that every
later module imports. Nothing functional ships here, but every other epic depends on it.

## Stories
| Story | Title |
|-------|-------|
| [1.1](../stories/story-1.1-scaffold-config-logging.md) | Project scaffold, config schema & logging |

## Definition of done
- Repo tree matches PRD §5 (app/backend, app/frontend, config/, docs/).
- `from core.config import get_settings` works and reflects `config/settings.yaml`.
- All services log structured JSON lines to stdout and `logs/`.
