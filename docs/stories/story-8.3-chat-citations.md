---
id: "8.3"
epic: epic-08
title: Chat view + citation panel
status: todo
depends: ["8.1", "6.3"]
---

# Story 8.3 — Chat view + citation panel

As a user, I select folders, ask questions, and see answers with verifiable source citations.

## Acceptance criteria
- [ ] Multi-select folder dropdown with "Select All"; selection required before sending; persisted in session.
- [ ] Message thread: user/assistant bubbles; assistant text renders `[n]` markers as clickable chips that highlight the matching citation card.
- [ ] Citation panel (right sidebar): card per source — filename + type icon, meeting date & title, section heading, page/slide number, highlighted excerpt.
- [ ] Optional filters: date range picker and theme multi-select, passed to `/api/query`.
- [ ] Conversation history kept in session state; "Export chat" downloads .txt (and .pdf when backend supports).
- [ ] Loading/streaming affordance and graceful error display (incl. 409 rebuild-required message).

## Tasks
- [ ] FolderSelector, ChatThread, MessageInput
- [ ] CitationPanel + marker↔card linking
- [ ] Filters + export
