---
title: "MeetingMind RAG — Product Requirements Document"
version: "2.0"
status: "Draft"
date: "June 2026"
prepared_for: "Directorate of Ranking & Accreditation"
primary_stack: "Python · React · Docker · ChromaDB"
---

# MeetingMind RAG
## Meeting Minutes Intelligence Platform
### Product Requirements Document · Version 2.0

---

| Field | Value |
|---|---|
| Product Name | MeetingMind RAG — Meeting Minutes Intelligence Platform |
| Document Type | Product Requirements Document (PRD) |
| Version | 2.0 — Revised Draft |
| Prepared For | Directorate of Ranking & Accreditation |
| Date | June 2026 |
| Status | Draft — Pending Review |
| Primary Stack | Python · React · Docker · ChromaDB |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement](#2-problem-statement)
3. [Goals & Success Metrics](#3-goals--success-metrics)
4. [System Architecture Overview](#4-system-architecture-overview)
5. [Folder & File Structure](#5-folder--file-structure)
6. [Module 1 — Document Ingestion & Conversion](#6-module-1--document-ingestion--conversion)
7. [Module 2 — Metadata Extraction & Structuring](#7-module-2--metadata-extraction--structuring)
8. [Module 3 — RAG Indexing Pipeline](#8-module-3--rag-indexing-pipeline)
9. [Module 4 — Query Interface (Web Application)](#9-module-4--query-interface-web-application)
10. [Credential & API Configuration](#10-credential--api-configuration)
11. [Containerisation — Docker](#11-containerisation--docker)
12. [Non-Functional Requirements](#12-non-functional-requirements)
13. [Technology Stack](#13-technology-stack)
14. [Delivery Plan — Sprint Breakdown](#14-delivery-plan--sprint-breakdown)
15. [Risks & Mitigations](#15-risks--mitigations)
16. [Out of Scope — Version 2.0](#16-out-of-scope--version-20)
17. [Approvals](#17-approvals)

---

## 1. Executive Summary

Institutional meeting minutes are a rich but under-utilised source of intelligence. They capture decisions, commitments, progress discussions, and recurring thematic threads — yet today they sit as isolated Word documents, PDFs, or presentation files that are difficult to search and even harder to query meaningfully.

**MeetingMind RAG** is an internal knowledge platform that:

- Accepts raw `.docx`, `.pdf`, and `.pptx` files uploaded directly through the web interface or dropped into a watched folder.
- Organises documents into named **Knowledge Folders** that users create and manage.
- Converts all supported documents into structured Markdown using Microsoft MarkItDown.
- Indexes them through a **depth semantic search** pipeline (ChromaDB + cross-encoder re-ranking) that retrieves not just surface-similar text but conceptually related passages across all selected folders.
- Exposes a chat-style interface where users select one or multiple Knowledge Folders, ask natural language questions, and receive consolidated answers with precise source citations (file name, meeting date, section, page/slide reference).
- Synthesises a **written findings report** from any multi-document query, suitable for sharing with stakeholders.

All API credentials — for embeddings, LLM inference, or other services — are managed through a secure in-app settings panel, never hard-coded. The entire system runs in a **Docker Compose** stack for one-command deployment.

A key immediate use-case is sustainability tracking: any stakeholder should be able to select the last three years of IQAC meeting minutes folders and ask *"What has been discussed regarding sustainability goals?"* and receive a consolidated, cited answer — plus a formatted findings report — without opening a single document.

---

## 2. Problem Statement

### Current Pain Points

- Meeting minutes are stored as unstructured `.docx`, `.pdf`, and `.pptx` files with no common schema or tagging.
- Cross-meeting queries (tracking a theme across months or years) require manual reading of every document.
- There is no single place to see all discussions on a topic such as sustainability, accreditation targets, or faculty development.
- Surface-level keyword search misses semantically related discussions even when exact terms differ.
- New team members have no efficient way to onboard to past decisions and institutional context.
- Source attribution is manual — staff cannot easily point to which meeting a claim came from.
- Setting up or changing the LLM/embedding provider requires touching source code.

### Opportunity

By organising documents into user-managed Knowledge Folders, converting all supported formats to structured Markdown, and building a depth semantic RAG pipeline on top, we transform a static archive into a living, queryable knowledge base with full source traceability — and make it configurable without code changes.

---

## 3. Goals & Success Metrics

| Goal | Success Metric |
|---|---|
| Query across meeting minutes via natural language | Any thematic question answered in < 8 seconds with source citations |
| Full source traceability | Every answer references document name, date, section, and page/slide number |
| Folder-scoped queries | User can select one or multiple Knowledge Folders; retrieval is bounded to those folders |
| Automated ingestion of new files | New file uploaded via UI or dropped in watched folder is indexed within 60 seconds |
| Depth semantic search | Conceptually related passages retrieved even when exact terms differ |
| Configurable API credentials | LLM, embedding, and other service keys managed through in-app settings; no restarts needed |
| Containerised deployment | Entire stack launched with `docker compose up` on any machine with Docker installed |
| Findings report generation | User can generate a formatted written report from any query result set |

---

## 4. System Architecture Overview

The system is composed of five independent, clearly bounded modules. Each can be developed, tested, and replaced independently. All modules run inside Docker containers orchestrated by Docker Compose.

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Docker Compose Stack                         │
│                                                                     │
│  ┌──────────────┐   ┌──────────────┐   ┌──────────────────────┐   │
│  │  Module 1    │   │  Module 2    │   │      Module 3        │   │
│  │  Ingestion   │──▶│  Metadata    │──▶│   RAG Indexing       │   │
│  │  & Convert   │   │  Extraction  │   │  (Depth Semantic)    │   │
│  └──────────────┘   └──────────────┘   └──────────────────────┘   │
│         ▲                                          │                │
│         │ Upload / Watch                           ▼                │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    Module 4 — Web App                        │  │
│  │   File Upload · Folder Manager · Chat UI · Findings Report   │  │
│  │                   FastAPI + React                            │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              Module 5 — Credential Manager                  │   │
│  │     In-app settings panel · Encrypted secrets store        │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  Shared Volumes: raw-data/ · processed/ · vector-store/ · config/  │
└─────────────────────────────────────────────────────────────────────┘
```

### Module Summary

| Module | Name | Responsibility |
|---|---|---|
| 1 | Document Ingestion & Conversion | Watches `raw-data/` and handles uploads. Converts `.docx`, `.pdf`, `.pptx` to enriched Markdown. |
| 2 | Metadata Extraction & Structuring | Extracts meeting date, title, attendees, agenda items, themes. Writes sidecar JSON. |
| 3 | RAG Indexing Pipeline | Chunks Markdown, generates embeddings, upserts into ChromaDB with folder-scoped metadata. Applies cross-encoder re-ranking for depth semantic search. |
| 4 | Query Interface (Web App) | Upload UI, Folder Manager, multi-folder selector, chat interface, source citation panel, findings report generator. |
| 5 | Credential Manager | Secure in-app settings for all external API keys (LLM, embedding, OCR). Encrypted at rest; injected into services at runtime. |

---

## 5. Folder & File Structure

All data files live under a clearly defined directory tree. The `raw-data/` directory is the single input point.

```
meetingmind/
│
├── raw-data/                        # Drop zone — original source files
│   ├── <folder-slug>/               # One sub-directory per Knowledge Folder
│   │   ├── *.docx
│   │   ├── *.pdf
│   │   └── *.pptx
│   └── registry.json                # Hash registry — tracks processed files
│
├── processed/
│   ├── markdown/                    # Enriched .md files (one per source document)
│   │   └── <folder-slug>/
│   ├── metadata/                    # Sidecar .json files (one per .md)
│   │   └── <folder-slug>/
│   └── reports/                     # Generated findings reports (.md + .pdf)
│
├── vector-store/                    # ChromaDB persistent store
│
├── config/
│   ├── settings.yaml                # Non-secret config (chunk size, model names)
│   ├── folders.json                 # Knowledge Folder definitions and metadata
│   └── .secrets.enc                 # AES-encrypted secrets file (managed by Module 5)
│
├── app/
│   ├── backend/                     # FastAPI application
│   │   ├── main.py
│   │   ├── routers/
│   │   │   ├── query.py
│   │   │   ├── folders.py
│   │   │   ├── upload.py
│   │   │   ├── reports.py
│   │   │   └── settings.py
│   │   ├── services/
│   │   │   ├── ingestion.py
│   │   │   ├── indexing.py
│   │   │   ├── retrieval.py
│   │   │   ├── reranker.py
│   │   │   └── credential_store.py
│   │   └── Dockerfile
│   │
│   └── frontend/                    # React application
│       ├── src/
│       │   ├── components/
│       │   │   ├── FolderManager/
│       │   │   ├── ChatPanel/
│       │   │   ├── CitationPanel/
│       │   │   ├── UploadModal/
│       │   │   ├── FindingsReport/
│       │   │   └── SettingsPanel/
│       │   └── pages/
│       └── Dockerfile
│
├── docker-compose.yml
├── docker-compose.override.yml      # Local dev overrides
└── logs/
```

---

## 6. Module 1 — Document Ingestion & Conversion

### Overview

This module handles two ingestion paths: (1) file upload via the web UI, and (2) file-watcher daemon monitoring `raw-data/<folder-slug>/` for new files. All supported file types are converted to enriched Markdown using Microsoft MarkItDown.

### Supported File Types

| Extension | Notes |
|---|---|
| `.docx` | Full text, tables, headers, tracked changes accepted |
| `.pdf` | Text-based PDFs extracted directly; scanned PDFs passed through OCR if an OCR API key is configured |
| `.pptx` | Slide titles, body text, speaker notes, and visible table content extracted per slide |

All other file types are rejected at upload with a clear error message. A warning is logged for any file dropped in the watched folder that is not a supported type.

### Functional Requirements

- Use `microsoft/markitdown` Python package for all three conversion types.
- After conversion, each `.md` file must include a YAML front-matter block containing:
  - `original_file` — filename
  - `original_path` — relative path within `raw-data/`
  - `knowledge_folder` — slug of the parent Knowledge Folder
  - `converted_at` — ISO 8601 timestamp
  - `file_hash` — SHA-256 of source file
  - `file_type` — `docx | pdf | pptx`
  - `markitdown_version`
  - `page_count` or `slide_count` (where available)
  - `doc_author` — from file metadata if available
  - `doc_last_modified` — from file metadata
  - `conversion_warnings` — array of any MarkItDown warnings
- For `.pptx` files, each slide's content must be grouped under a Markdown heading: `## Slide N — <slide title>`.
- For `.pdf` files, page breaks must be indicated with a comment: `<!-- page N -->`.
- Maintain `registry.json` mapping file hashes to converted `.md` paths to prevent duplicate processing.
- If a file is updated (hash change), re-convert and overwrite the `.md`; log the event.
- Expose CLI: `python ingest.py watch` (daemon) and `python ingest.py batch` (one-shot).

---

## 7. Module 2 — Metadata Extraction & Structuring

### Overview

This module reads each `.md` file and extracts structured meeting metadata. It writes a sidecar JSON to `processed/metadata/<folder-slug>/` and enriches the `.md` front-matter. Extraction uses heuristic parsing first; falls back to a configured LLM API call for unstructured documents.

### Metadata Schema

| Field | Description | Required |
|---|---|---|
| `meeting_date` | Date of meeting. Parsed from title, header, or body. | Required |
| `meeting_title` | Name/title of the meeting. | Required |
| `venue` | Room name or online platform. | Optional |
| `attendees` | List of names and/or roles present. | Optional |
| `agenda_items` | Array of agenda topic strings. | Required |
| `action_items` | Tasks assigned, with owner if mentioned. | Optional |
| `themes` | Auto-detected topic tags (sustainability, ranking, accreditation, etc.). | Auto |
| `knowledge_folder` | Slug of the parent folder. | Required |
| `original_doc` | Filename and SHA-256 hash. | Required |
| `file_type` | `docx`, `pdf`, or `pptx`. | Required |
| `slide_count` / `page_count` | From Module 1 front-matter. | Optional |

### Theme Detection

Themes are detected by matching against a configurable keyword taxonomy stored in `config/settings.yaml`. Default themes include: `sustainability`, `accreditation`, `ranking`, `faculty-development`, `research`, `infrastructure`, `finance`, `governance`. Additional themes can be added without code changes.

---

## 8. Module 3 — RAG Indexing Pipeline

### Overview

This module takes enriched `.md` files and builds a queryable vector index. It implements **depth semantic search** using a two-stage retrieval pipeline: (1) bi-encoder dense retrieval from ChromaDB, followed by (2) cross-encoder re-ranking to surface the most semantically relevant passages — not just the most lexically similar ones.

### Functional Requirements

- **Embedding model**: Configurable via Credential Manager. Default: `sentence-transformers/all-MiniLM-L6-v2` (local). Switchable to OpenAI `text-embedding-3-small`, Cohere, or any API-compatible provider.
- **Chunking strategy**: Recursive character splitter, target 512 tokens, 64-token overlap. Respects Markdown heading boundaries — a chunk never crosses a heading boundary.
- **Per-chunk metadata stored in ChromaDB**:
  - `source_file`, `knowledge_folder`, `meeting_date`, `meeting_title`
  - `agenda_item` (nearest heading above the chunk)
  - `chunk_index`, `original_doc_hash`
  - `page_number` (PDF) or `slide_number` (PPTX) where applicable
  - `themes` (from Module 2)
- **Depth Semantic Search — Two-Stage Retrieval**:
  1. **Stage 1 — Dense retrieval**: Retrieve top-20 candidate chunks from ChromaDB using cosine similarity on bi-encoder embeddings.
  2. **Stage 2 — Cross-encoder re-ranking**: Pass the query and each candidate to a cross-encoder model (`cross-encoder/ms-marco-MiniLM-L-6-v2` by default, configurable). Re-rank and return top-5.
  - This ensures that passages discussing a concept using different vocabulary (e.g., *"carbon footprint reduction"* vs *"sustainability goals"*) are still surfaced.
- **Folder-scoped retrieval**: ChromaDB `where` filter applied on `knowledge_folder` field. Multi-folder queries use `$in` operator.
- **Idempotency**: Re-indexing the same file (same hash) is a no-op.
- **Incremental updates**: Only the changed or new document is re-indexed.
- **Python API surface**: `index_document(md_path, folder_slug)`, `delete_document(md_path)`, `rebuild_index(folder_slug=None)`, `query(text, folder_slugs, top_k=5)`.

---

## 9. Module 4 — Query Interface (Web Application)

### Overview

The web application is a single-page application with four primary views: **Folder Manager**, **Chat**, **Findings Report**, and **Settings**. It is served by a React frontend backed by a FastAPI API layer.

### 9.1 Folder Manager

- **Create Folder**: User enters a folder name; a slug is auto-generated. An optional description can be added.
- **Upload Files**: Drag-and-drop or browse upload within a selected folder. Supported types: `.docx`, `.pdf`, `.pptx`. Unsupported types show a clear rejection message.
- **Folder Contents**: List of documents in a folder with name, file type badge, upload date, page/slide count, indexing status (Pending · Processing · Indexed · Error).
- **Delete Document**: Removes the source file, its `.md`, sidecar JSON, and all index entries.
- **Delete Folder**: Cascading delete of all contents and index entries, with a confirmation dialog.
- **Folder Knowledge Check**: A per-folder summary card showing: document count, date range of meetings, detected themes (as tag pills), and last indexed timestamp.

### 9.2 Chat Interface

- **Folder Selector**: Multi-select dropdown at the top of the chat. User picks one or more Knowledge Folders. Retrieval is scoped to the selected folders only. A "Select All" shortcut is available.
- **Chat Panel**: Conversational message thread. Each assistant message includes inline citation markers `[1]`, `[2]`, etc.
- **Citation Panel**: Right sidebar. Each citation card shows:
  - Document filename and file type icon
  - Meeting date and title
  - Section heading (agenda item) where the passage was found
  - Page number (PDF) or Slide number (PPTX) where applicable
  - Highlighted excerpt (the actual retrieved chunk text)
- **Conversation history**: Retained within the session.
- **Optional date range filter**: Restrict retrieval to meetings within a date range.
- **Optional theme filter**: Restrict retrieval to documents tagged with specific themes.
- **Export chat**: Download conversation as plain text or PDF.

### 9.3 Findings Report Generator

- Accessible after any query or from the toolbar.
- User can select a query or a topic (free text) and optionally specify:
  - Date range
  - Knowledge Folders to include
  - Themes to focus on
- The system retrieves all relevant passages and asks the LLM to produce a structured written report containing:
  - **Executive Summary**: 2–3 paragraph overview of findings.
  - **Detailed Findings**: Grouped by theme or agenda item. Each point cites its source.
  - **Timeline of Discussions**: Chronological list of when the topic was raised across meetings.
  - **Recurring Points**: Topics that appear across three or more meetings.
  - **Gaps & Unanswered Items**: Discussions that were raised but had no recorded resolution.
- Report is saved to `processed/reports/` and can be downloaded as `.md` or `.pdf`.

### 9.4 Backend — FastAPI Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/query` | `{ question, folder_slugs, filters }` → `{ answer, sources }` |
| `POST` | `/api/report` | `{ topic, folder_slugs, date_range, themes }` → `{ report_md, report_path }` |
| `GET` | `/api/folders` | List all Knowledge Folders with stats |
| `POST` | `/api/folders` | Create a new Knowledge Folder |
| `DELETE` | `/api/folders/{slug}` | Delete folder and all its contents |
| `POST` | `/api/folders/{slug}/upload` | Upload one or more files to a folder |
| `DELETE` | `/api/folders/{slug}/documents/{doc_id}` | Delete a single document |
| `GET` | `/api/folders/{slug}/status` | Knowledge check — document count, themes, date range |
| `GET` | `/api/settings` | Get current (non-secret) config |
| `POST` | `/api/settings` | Update config or credentials (see Module 5) |
| `GET` | `/api/health` | Index stats, version, last ingestion time |

---

## 10. Credential & API Configuration

### Overview

No API key, model name, or service URL is ever hard-coded in source code or committed to version control. All configurable parameters are managed through the in-app **Settings Panel** and persisted to `config/.secrets.enc` (AES-256 encrypted) and `config/settings.yaml` (non-secret config).

### Configurable Parameters

| Parameter Group | Parameters |
|---|---|
| **LLM Provider** | Provider type (`anthropic`, `openai`, `azure-openai`, `ollama`, `custom`), API Key, Base URL, Model name, Max tokens, Temperature |
| **Embedding Provider** | Provider type (`sentence-transformers`, `openai`, `cohere`, `custom`), API Key, Base URL, Model name |
| **Re-ranker** | Provider type (`local`, `cohere`, `custom`), API Key, Model name |
| **OCR Provider** | Provider type (`none`, `azure-cognitive`, `google-vision`, `custom`), API Key, Endpoint |
| **Chunking** | Chunk size (tokens), Chunk overlap (tokens), Heading-boundary enforcement (bool) |
| **Retrieval** | Stage-1 candidate count (default: 20), Stage-2 top-k (default: 5), Similarity threshold |
| **Theme Taxonomy** | Editable list of theme keywords via the UI |

### Settings Panel UI

- Organised into tabs: **LLM**, **Embeddings**, **Re-ranker**, **OCR**, **Search**, **Themes**.
- Secret fields (API keys) are masked by default; reveal on click.
- "Test Connection" button per provider — sends a test request and shows latency / success status.
- On save, non-secret values are written to `settings.yaml`; secrets are AES-256 encrypted and written to `.secrets.enc`. The encryption key is derived from a master password set on first launch and stored as a Docker secret or environment variable.
- Changing the embedding provider triggers a prompt: *"Changing embedding provider requires re-indexing all documents. Proceed?"*

### Environment Variable Fallback

All credentials can alternatively be supplied as environment variables (e.g., `MEETINGMIND_LLM_API_KEY`), which take precedence over the encrypted store. This supports CI/CD and Kubernetes deployments where secrets are injected externally.

---

## 11. Containerisation — Docker

### Overview

The entire application runs as a Docker Compose stack. A single command starts all services. There are no external service dependencies — the vector store, API, and frontend all run in containers with shared named volumes.

### Services

| Service | Base Image | Role |
|---|---|---|
| `frontend` | `node:20-alpine` (build) → `nginx:alpine` (serve) | React SPA served via nginx |
| `backend` | `python:3.11-slim` | FastAPI app — query, upload, folder, report, settings endpoints |
| `worker` | `python:3.11-slim` | Background ingestion worker — file watcher, MarkItDown conversion, indexing |
| `vectordb` | `chromadb/chroma:latest` | ChromaDB in server mode |

### docker-compose.yml Structure

```yaml
version: "3.9"

services:
  frontend:
    build: ./app/frontend
    ports: ["3000:80"]
    depends_on: [backend]

  backend:
    build: ./app/backend
    ports: ["8000:8000"]
    volumes:
      - raw-data:/data/raw-data
      - processed:/data/processed
      - config:/data/config
      - logs:/data/logs
    env_file: .env          # MEETINGMIND_SECRET_KEY and optional credential overrides
    depends_on: [vectordb]

  worker:
    build: ./app/backend
    command: python ingest.py watch
    volumes:
      - raw-data:/data/raw-data
      - processed:/data/processed
      - config:/data/config
      - logs:/data/logs
    depends_on: [backend, vectordb]

  vectordb:
    image: chromadb/chroma:latest
    volumes:
      - vector-store:/chroma/chroma

volumes:
  raw-data:
  processed:
  vector-store:
  config:
  logs:
```

### Startup

```bash
# First launch
cp .env.example .env          # Set MEETINGMIND_SECRET_KEY
docker compose up --build -d  # Build and start all services

# Subsequent launches
docker compose up -d

# View logs
docker compose logs -f worker

# Rebuild index
docker compose exec backend python ingest.py batch
```

### Production Deployment Notes

- Supply `MEETINGMIND_SECRET_KEY` as an environment variable or Docker secret — never in the image.
- Use `docker compose -f docker-compose.yml -f docker-compose.prod.yml up` for production overrides (resource limits, restart policies, log drivers).
- Persistent volumes (`raw-data`, `processed`, `vector-store`, `config`) should be backed by a mounted host directory or a managed volume in production.
- nginx in the frontend container handles static file serving and proxies `/api` requests to the backend.

---

## 12. Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Performance** | Query-to-response latency under 8 seconds for a corpus of up to 500 documents (including re-ranking). |
| **Scalability** | System must handle up to 2,000 documents without architectural changes. |
| **Privacy** | All data stays on-premises. The only external call is to the configured LLM/embedding API. Configurable to use local Ollama (zero external calls). |
| **Reliability** | Ingestion worker must survive crashes and resume from the last unprocessed file on restart. |
| **Maintainability** | Each module has its own `requirements.txt`, `Dockerfile`, and `README.md`. |
| **Observability** | Structured JSON logs for all ingestion events, index updates, query calls, and settings changes. Log level configurable via `settings.yaml`. |
| **Security** | Secrets AES-256 encrypted at rest. No keys in code, images, or `docker-compose.yml`. Environment variable fallback supported. |
| **Portability** | Stack runs on any machine with Docker and Docker Compose v2 installed — Linux, macOS, or Windows (WSL2). |
| **Upgrade safety** | ChromaDB schema migrations handled automatically on container start. Markdown and metadata schema versioned in front-matter. |

---

## 13. Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| Conversion | `microsoft/markitdown` | Official Microsoft library; handles `.docx`, `.pdf`, `.pptx` faithfully |
| File Watching | `watchdog` (Python) | Cross-platform, production-grade filesystem event monitoring |
| Stage-1 Embeddings | `sentence-transformers` / configurable | Local-first; swap-friendly interface |
| Stage-2 Re-ranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` / configurable | Depth semantic relevance; avoids vocabulary mismatch misses |
| Vector Store | ChromaDB (server mode) | Embedded-friendly, persistent, no extra infrastructure |
| Backend API | FastAPI (Python) | Async, auto-documented, lightweight |
| LLM | Anthropic Claude API (default) / configurable | High-quality synthesis; swap to OpenAI, Azure, or local Ollama |
| Frontend | React + Tailwind CSS | Clean component model for multi-panel layout |
| Containerisation | Docker Compose | Single-command deployment; reproducible across environments |
| Secrets | AES-256 (cryptography lib) | Lightweight, no external key management dependency |
| Report Export | `weasyprint` (PDF) | Pure Python; no headless browser needed |

---

## 14. Delivery Plan — Sprint Breakdown

Each sprint is one week. Scope is designed for a single developer working part-time.

| Sprint | Scope | Week |
|---|---|---|
| 1 | Project scaffolding — folder structure, Docker Compose skeleton, CI lint, `settings.yaml` schema. | 1 |
| 2 | Module 5 — Credential Manager: encrypted store, settings API endpoints, settings panel UI skeleton. | 2 |
| 3 | Module 1 — MarkItDown integration for `.docx`, `.pdf`, `.pptx`; front-matter enrichment; batch mode. | 3 |
| 4 | Module 1 — File watcher daemon, hash registry, update detection, upload API endpoint. | 4 |
| 5 | Module 4 — Folder Manager UI: create/delete folder, upload files, folder knowledge check view. | 5 |
| 6 | Module 2 — Heuristic metadata extraction (date, title, agenda items, themes taxonomy). | 6 |
| 7 | Module 2 — LLM-assisted extraction fallback; sidecar JSON; theme detection configurable. | 7 |
| 8 | Module 3 — Chunking pipeline, bi-encoder embedding generation, ChromaDB upsert with folder metadata. | 8 |
| 9 | Module 3 — Cross-encoder re-ranking (depth semantic search), folder-scoped query, idempotency. | 9 |
| 10 | Module 4 — Chat UI: multi-folder selector, citation panel, source cards, date/theme filters. | 10 |
| 11 | Module 4 — Findings Report generator: LLM report synthesis, `.md` + `.pdf` export. | 11 |
| 12 | Module 4 — Settings Panel: tabbed credentials UI, "Test Connection", theme taxonomy editor. | 12 |
| 13 | Docker hardening: production Compose file, nginx config, volume persistence, `.env.example`. | 13 |
| 14 | Integration testing across all modules end-to-end, performance tuning, full documentation. | 14 |

---

## 15. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Scanned PDFs produce empty Markdown (no text layer). | High | Detect empty conversion output; route to configured OCR API automatically; flag in UI if no OCR key is set. |
| PPTX files with image-heavy slides lose content on conversion. | Medium | Log conversion warnings; show a flag on the document card in Folder Manager; allow manual re-upload with notes. |
| Cross-encoder re-ranking adds latency on large candidate sets. | Medium | Stage-1 candidate count tunable via settings; cross-encoder can be disabled per-query if latency is critical. |
| Credential encryption key lost. | High | Warn on first launch to back up the key. Document recovery path (re-enter all credentials via UI). |
| Changing embedding provider mid-project causes stale index. | High | Detect embedding model mismatch at query time; block query and prompt user to rebuild index. |
| Meeting minutes have inconsistent structure across years. | High | Module 2 uses LLM extraction as fallback; all fields except `meeting_date` are optional. |
| Docker volume data loss on host failure. | Medium | Document volume backup procedures; support bind-mount to a NAS or external disk. |

---

## 16. Out of Scope — Version 2.0

- User authentication and role-based access control (planned for v2.1).
- Automatic meeting minute generation or transcription from audio.
- Email or notification alerts for new meeting content.
- Multi-tenant support (multiple departments with separate indices).
- Real-time collaborative query sessions.
- Mobile-native application.

---

## 17. Approvals

| Role | Name | Signature & Date |
|---|---|---|
| Document Author | | |
| Director, Ranking & Accreditation | | |
| Technical Reviewer | | |

---

*MeetingMind RAG — PRD v2.0 · Open-sourced as part of the [MeetingMind project](https://github.com/davidrajm/MeetingMind)*
