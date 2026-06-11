---
id: epic-05
title: RAG Indexing & Depth Semantic Retrieval (Module 3)
status: todo
prd_refs: ["§8 Module 3", "Sprints 8–9"]
---

# Epic 5 — RAG Indexing & Depth Semantic Retrieval

## Goal
Markdown chunks (≈512 tokens, 64 overlap, never crossing a heading) are embedded and upserted into
ChromaDB with folder/date/theme/page metadata. Queries run a two-stage pipeline: dense top-20 from
ChromaDB filtered by `knowledge_folder $in [...]`, then cross-encoder re-rank to top-5. Re-indexing
an unchanged file is a no-op. Answers are composed by a configurable LLM provider with an
extractive fallback when no provider is configured.

## Stories
| Story | Title |
|-------|-------|
| [5.1](../stories/story-5.1-chunker.md) | Heading-aware chunker |
| [5.2](../stories/story-5.2-embeddings.md) | Embedding provider abstraction |
| [5.3](../stories/story-5.3-index-service.md) | ChromaDB index service (upsert/delete/rebuild) |
| [5.4](../stories/story-5.4-two-stage-retrieval.md) | Two-stage retrieval with cross-encoder re-ranking |
| [5.5](../stories/story-5.5-llm-answer-composer.md) | LLM provider abstraction + answer composer |

## Definition of done
- Python API surface exists: `index_document`, `delete_document`, `rebuild_index`, `query`.
- A query about "sustainability goals" surfaces a chunk that only says "carbon footprint reduction".
- Multi-folder scoping, date-range and theme filters verified.
- Embedding-model mismatch between index and settings is detected and blocks querying with a clear error.
