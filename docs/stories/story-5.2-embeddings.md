---
id: "5.2"
epic: epic-05
title: Embedding provider abstraction
status: done
depends: ["1.1", "2.1"]
---

# Story 5.2 — Embedding provider abstraction

As the system, I embed text through a provider interface so the model is swappable via Settings
(sentence-transformers default; OpenAI/Cohere/custom via API).

## Acceptance criteria
- [x] `services/embeddings.py: get_embedder() -> Embedder` with `embed_documents(texts) -> list[vec]`, `embed_query(text) -> vec`, `model_id` property.
- [x] Providers: `sentence-transformers` (local, lazy model load, default `all-MiniLM-L6-v2`), `openai` (`text-embedding-3-small`, key via credential store), `cohere`, `custom` (OpenAI-compatible base_url). Selection from settings.
- [x] `model_id` (provider:model) is stored with the index so mismatch is detectable (story 5.3/5.4).
- [x] Provider errors surface as `EmbeddingProviderError` with actionable message (e.g. missing key).

## Tasks
- [x] Embedder protocol + factory from settings
- [x] sentence-transformers impl (lazy singleton)
- [x] OpenAI-compatible HTTP impl (httpx)
- [x] Unit test with local model on 2 short texts (cosine sanity)
