---
id: "8.2"
epic: epic-08
title: Folder Manager view
status: todo
depends: ["8.1", "6.1", "6.2"]
---

# Story 8.2 — Folder Manager view

As a user, I create folders, upload documents, watch indexing status, and see what each folder knows.

## Acceptance criteria
- [ ] Folder grid/list with create dialog (name → live slug preview, optional description).
- [ ] Folder detail: drag-and-drop + browse upload (multi-file); unsupported types rejected inline with message; per-file progress.
- [ ] Document table: name, type badge (docx/pdf/pptx), upload date, page/slide count, status chip (Pending/Processing/Indexed/Error, polled while pending), conversion-warning flag.
- [ ] Knowledge check card: doc count, meeting date range, theme tag pills, last indexed time.
- [ ] Delete document and delete folder (confirmation dialog spelling out cascade).

## Tasks
- [ ] FolderList/FolderCard/CreateFolderDialog
- [ ] UploadDropzone + rejection handling
- [ ] DocumentTable with status polling
- [ ] KnowledgeCheckCard; delete flows
