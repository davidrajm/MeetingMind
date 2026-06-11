---
id: "3.1"
epic: epic-03
title: MarkItDown conversion + front-matter enrichment
status: todo
depends: ["1.1"]
---

# Story 3.1 — MarkItDown conversion + front-matter enrichment

As the pipeline, I convert `.docx`/`.pdf`/`.pptx` to Markdown enriched with the PRD §6 YAML
front-matter so downstream modules have full provenance.

## Acceptance criteria
- [ ] `services/ingestion.py: convert_file(src_path, folder_slug) -> ConversionResult` using `markitdown`.
- [ ] Front-matter contains all PRD §6 fields: original_file, original_path, knowledge_folder, converted_at, file_hash (SHA-256), file_type, markitdown_version, page_count/slide_count, doc_author, doc_last_modified, conversion_warnings, schema_version.
- [ ] PPTX output groups content under `## Slide N — <title>` (post-process MarkItDown output; slide_count from python-pptx metadata).
- [ ] PDF output contains `<!-- page N -->` markers (pdfminer page split) and page_count.
- [ ] Empty conversion output (scanned PDF, no text layer) → flagged `needs_ocr: true` in front-matter + warning logged (OCR routing is the configured-provider hook).
- [ ] Unsupported extensions raise `UnsupportedFileType`.

## Tasks
- [ ] Hashing + metadata probing (docx/pptx core properties, pdf info)
- [ ] MarkItDown invocation + warning capture
- [ ] PPTX slide-heading and PDF page-marker post-processing
- [ ] Front-matter writer (`python-frontmatter`)
- [ ] Unit test with fixture docx/pdf/pptx
