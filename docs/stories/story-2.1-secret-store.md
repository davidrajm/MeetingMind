---
id: "2.1"
epic: epic-02
title: Encrypted credential store + env fallback
status: todo
depends: ["1.1"]
---

# Story 2.1 — Encrypted credential store + env fallback

As an operator, I want API keys AES-encrypted at rest and overridable by environment variables,
so no secret ever appears in code, git, or images.

## Acceptance criteria
- [ ] `services/credential_store.py`: `set_secret(name, value)`, `get_secret(name)`, `list_secret_names()`, `delete_secret(name)`.
- [ ] Secrets persisted to `config/.secrets.enc` encrypted with Fernet (AES-128-CBC+HMAC) using a key derived from `MEETINGMIND_SECRET_KEY` via PBKDF2-HMAC-SHA256 (per PRD "AES encrypted, key from master password").
- [ ] Env var `MEETINGMIND_<NAME>` takes precedence over the store on read.
- [ ] Missing `MEETINGMIND_SECRET_KEY` → clear startup error telling the user to set it (and to back it up).
- [ ] File on disk is not plaintext-greppable for stored values (verified in test).

## Tasks
- [ ] Implement key derivation + Fernet wrapper
- [ ] Implement store CRUD with atomic file writes
- [ ] Env-override resolution
- [ ] Unit test: roundtrip, override precedence, ciphertext opacity
