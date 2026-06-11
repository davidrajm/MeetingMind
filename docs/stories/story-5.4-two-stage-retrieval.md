---
id: "5.4"
epic: epic-05
title: Two-stage retrieval with cross-encoder re-ranking
status: todo
depends: ["5.3"]
---

# Story 5.4 — Two-stage retrieval (depth semantic search)

As a user, my query retrieves conceptually related passages — not just lexical matches — scoped
to my selected folders and optional date/theme filters.

## Acceptance criteria
- [ ] `services/retrieval.py: query(text, folder_slugs, top_k=5, date_range=None, themes=None, use_reranker=True) -> list[RetrievedChunk]`.
- [ ] Stage 1: Chroma similarity search, `n_results = stage1_candidates` (default 20), `where {knowledge_folder: {$in: folder_slugs}}` plus date-range (meeting_date stored ISO, lexicographic compare) and theme filters.
- [ ] Stage 2: `services/reranker.py` scores (query, candidate) pairs with `cross-encoder/ms-marco-MiniLM-L-6-v2` (configurable; lazy-loaded), returns top_k by score; can be disabled per-query.
- [ ] Similarity threshold from settings drops weak candidates; empty result returns cleanly.
- [ ] `RetrievedChunk` carries text + all citation metadata + dense & rerank scores.
- [ ] `IndexModelMismatch` propagates as a clear error (API turns it into HTTP 409 "rebuild required").

## Tasks
- [ ] Where-clause builder (folders/dates/themes)
- [ ] Reranker service (lazy CrossEncoder singleton)
- [ ] Vocabulary-mismatch test: "sustainability goals" query finds "carbon footprint reduction" chunk
