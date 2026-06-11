---
id: "8.2"
epic: epic-08
title: Folder Manager view
status: done
depends: ["8.1", "6.1", "6.2"]
---

# Story 8.2 — Folder Manager view

As a user, I create folders, upload documents, watch indexing status, and see what each folder knows.

## Acceptance criteria
- [x] Folder grid/list with create dialog (name → live slug preview, optional description).
- [x] Folder detail: drag-and-drop + browse upload (multi-file); unsupported types rejected inline with message; per-file progress.
- [x] Document table: name, type badge (docx/pdf/pptx), upload date, page/slide count, status chip (Pending/Processing/Indexed/Error, polled while pending), conversion-warning flag.
- [x] Knowledge check card: doc count, meeting date range, theme tag pills, last indexed time.
- [x] Delete document and delete folder (confirmation dialog spelling out cascade).

## Tasks
- [x] FolderList/FolderCard/CreateFolderDialog
- [x] UploadDropzone + rejection handling
- [x] DocumentTable with status polling
- [x] KnowledgeCheckCard; delete flows
