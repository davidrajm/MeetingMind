---
id: "5.1"
epic: epic-05
title: Heading-aware chunker
status: done
depends: ["3.1"]
---

# Story 5.1 — Heading-aware chunker

As the indexer, I split Markdown into ~512-token chunks with 64-token overlap that never cross a
heading boundary, each chunk knowing its nearest heading and page/slide number.

## Acceptance criteria
- [x] `services/chunking.py: chunk_markdown(md_text, front_matter) -> list[Chunk]`.
- [x] Sections split on headings; long sections recursively split (paragraph → sentence) targeting `chunk_size_tokens` with `chunk_overlap_tokens` overlap (defaults 512/64 from settings; token count ≈ len/4 heuristic or tiktoken if available).
- [x] `Chunk` carries: text, chunk_index, agenda_item (nearest heading above), page_number (from `<!-- page N -->`) or slide_number (from `## Slide N — …`), char offsets.
- [x] No chunk crosses a heading boundary when `heading_boundary: true` (default).
- [x] Front-matter is excluded from chunk text.

## Tasks
- [x] Heading/section parser tracking pages & slides
- [x] Recursive splitter with overlap
- [x] Unit tests: boundary respect, overlap, page/slide attribution
