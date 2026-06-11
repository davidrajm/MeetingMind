---
id: "5.2"
epic: epic-05
title: Embedding provider abstraction
status: todo
depends: ["1.1", "2.1"]
---

# Story 5.2 — Embedding provider abstraction

As the system, I embed text through a provider interface so the model is swappable via Settings
(sentence-transformers default; OpenAI/Cohere/custom via API).

## Acceptance criteria
- [ ] `services/embeddings.py: get_embedder() -> Embedder` with `embed_documents(texts) -> list[vec]`, `embed_query(text) -> vec`, `model_id` property.
- [ ] Providers: `sentence-transformers` (local, lazy model load, default `all-MiniLM-L6-v2`), `openai` (`text-embedding-3-small`, key via credential store), `cohere`, `custom` (OpenAI-compatible base_url). Selection from settings.
- [ ] `model_id` (provider:model) is stored with the index so mismatch is detectable (story 5.3/5.4).
- [ ] Provider errors surface as `EmbeddingProviderError` with actionable message (e.g. missing key).

## Tasks
- [ ] Embedder protocol + factory from settings
- [ ] sentence-transformers impl (lazy singleton)
- [ ] OpenAI-compatible HTTP impl (httpx)
- [ ] Unit test with local model on 2 short texts (cosine sanity)
