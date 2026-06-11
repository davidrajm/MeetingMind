---
id: "8.3"
epic: epic-08
title: Chat view + citation panel
status: done
depends: ["8.1", "6.3"]
---

# Story 8.3 — Chat view + citation panel

As a user, I select folders, ask questions, and see answers with verifiable source citations.

## Acceptance criteria
- [x] Multi-select folder dropdown with "Select All"; selection required before sending; persisted in session.
- [x] Message thread: user/assistant bubbles; assistant text renders `[n]` markers as clickable chips that highlight the matching citation card.
- [x] Citation panel (right sidebar): card per source — filename + type icon, meeting date & title, section heading, page/slide number, highlighted excerpt.
- [x] Optional filters: date range picker and theme multi-select, passed to `/api/query`.
- [x] Conversation history kept in session state; "Export chat" downloads .txt (and .pdf when backend supports).
- [x] Loading/streaming affordance and graceful error display (incl. 409 rebuild-required message).

## Tasks
- [x] FolderSelector, ChatThread, MessageInput
- [x] CitationPanel + marker↔card linking
- [x] Filters + export
