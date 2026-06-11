---
id: epic-02
title: Credential & Settings Manager (Module 5)
status: todo
prd_refs: ["§10 Credential & API Configuration", "Sprint 2"]
---

# Epic 2 — Credential & Settings Manager

## Goal
No secret ever lives in code or git. Secrets are AES-encrypted at rest in `config/.secrets.enc`
(key derived from `MEETINGMIND_SECRET_KEY`), environment variables override the store, and all
non-secret config round-trips through `config/settings.yaml` via the settings API.

## Stories
| Story | Title |
|-------|-------|
| [2.1](../stories/story-2.1-secret-store.md) | Encrypted credential store + env fallback |
| [2.2](../stories/story-2.2-settings-api.md) | Settings service & API endpoints |

## Definition of done
- Secrets written via API are unreadable on disk; decrypt only with the master key.
- `MEETINGMIND_LLM_API_KEY`-style env vars take precedence over the encrypted store.
- `GET /api/settings` never returns secret values (masked); `POST /api/settings` persists both kinds.
- Test-connection endpoint reports success/latency per provider.
