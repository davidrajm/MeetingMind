---
id: "5.4"
epic: epic-05
title: Two-stage retrieval with cross-encoder re-ranking
status: done
depends: ["5.3"]
---

# Story 5.4 — Two-stage retrieval (depth semantic search)

As a user, my query retrieves conceptually related passages — not just lexical matches — scoped
to my selected folders and optional date/theme filters.

## Acceptance criteria
- [x] `services/retrieval.py: query(text, folder_slugs, top_k=5, date_range=None, themes=None, use_reranker=True) -> list[RetrievedChunk]`.
- [x] Stage 1: Chroma similarity search, `n_results = stage1_candidates` (default 20), `where {knowledge_folder: {$in: folder_slugs}}` plus date-range (meeting_date stored ISO, lexicographic compare) and theme filters.
- [x] Stage 2: `services/reranker.py` scores (query, candidate) pairs with `cross-encoder/ms-marco-MiniLM-L-6-v2` (configurable; lazy-loaded), returns top_k by score; can be disabled per-query.
- [x] Similarity threshold from settings drops weak candidates; empty result returns cleanly.
- [x] `RetrievedChunk` carries text + all citation metadata + dense & rerank scores.
- [x] `IndexModelMismatch` propagates as a clear error (API turns it into HTTP 409 "rebuild required").

## Tasks
- [x] Where-clause builder (folders/dates/themes)
- [x] Reranker service (lazy CrossEncoder singleton)
- [x] Vocabulary-mismatch test: "sustainability goals" query finds "carbon footprint reduction" chunk
