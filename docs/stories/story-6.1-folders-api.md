---
id: "6.1"
epic: epic-06
title: Folders API (CRUD, status, document delete)
status: todo
depends: ["1.1"]
---

# Story 6.1 — Folders API

As a user, I create and manage Knowledge Folders and see per-folder knowledge stats.

## Acceptance criteria
- [ ] `config/folders.json` registry: slug, name, description, created_at. Slug auto-generated from name (kebab, deduped).
- [ ] `GET /api/folders` → folders with stats (doc count, indexed count). `POST /api/folders` `{name, description?}` → creates registry entry + `raw-data/<slug>/`. Duplicate name → 409.
- [ ] `GET /api/folders/{slug}/status` → document list (name, file_type, upload date, page/slide count, indexing status Pending/Processing/Indexed/Error) + knowledge check: doc count, meeting date range, themes (union of sidecars), last indexed timestamp.
- [ ] `DELETE /api/folders/{slug}` → cascading delete: raw files, markdown, sidecars, registry rows, vector entries.
- [ ] `DELETE /api/folders/{slug}/documents/{doc_id}` (doc_id = source hash) → same cascade for one document.

## Tasks
- [ ] Folder registry service (atomic JSON)
- [ ] Document status derivation (registry + sidecar + index presence)
- [ ] `routers/folders.py` + cascade deletes
- [ ] Endpoint tests
