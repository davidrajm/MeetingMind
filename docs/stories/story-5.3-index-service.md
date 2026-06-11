---
id: "5.3"
epic: epic-05
title: ChromaDB index service (upsert/delete/rebuild)
status: todo
depends: ["5.1", "5.2"]
---

# Story 5.3 — ChromaDB index service

As the indexer, I upsert chunks with rich metadata into ChromaDB, idempotently, with delete and
rebuild operations.

## Acceptance criteria
- [ ] `services/indexing.py` implements the PRD §8 API: `index_document(md_path, folder_slug)`, `delete_document(md_path | doc_hash)`, `rebuild_index(folder_slug=None)`.
- [ ] Chroma client: `HttpClient` when `CHROMA_HOST` set (Docker), else `PersistentClient` at `vector-store/` (local dev). Single collection `meetingmind` with `embedding_model` recorded in collection metadata.
- [ ] Per-chunk metadata: source_file, knowledge_folder, meeting_date, meeting_title, agenda_item, chunk_index, original_doc_hash, page_number/slide_number, themes (comma-joined — Chroma scalar constraint), file_type.
- [ ] Chunk IDs deterministic: `<doc_hash>:<chunk_index>` → re-indexing same hash is a no-op (skip if IDs for hash already present); changed doc → old hash's chunks deleted, new upserted.
- [ ] Collection embedding_model mismatch with current settings → `IndexModelMismatch` raised (used by query path and rebuild prompt).

## Tasks
- [ ] Chroma client factory + collection bootstrap
- [ ] index/delete/rebuild implementations
- [ ] Idempotency + mismatch tests (PersistentClient tmpdir)
