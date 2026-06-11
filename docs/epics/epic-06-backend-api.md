---
id: epic-06
title: Backend API (Module 4 — FastAPI)
status: todo
prd_refs: ["§9.4 Backend Endpoints", "Sprints 4–5, 10"]
---

# Epic 6 — Backend API

## Goal
Implement the full PRD §9.4 endpoint table in FastAPI: folder CRUD with cascading delete,
multi-file upload that triggers the convert→extract→index pipeline, the `/api/query` endpoint
returning `{answer, sources}` with citation payloads, and `/api/health`.

## Stories
| Story | Title |
|-------|-------|
| [6.1](../stories/story-6.1-folders-api.md) | Folders API (CRUD, status, document delete) |
| [6.2](../stories/story-6.2-upload-pipeline.md) | Upload API + processing pipeline trigger |
| [6.3](../stories/story-6.3-query-health-api.md) | Query API + health endpoint |

## Definition of done
- Every endpoint in PRD §9.4 responds per spec (verified via httpx test script / Swagger).
- Uploading a file ends with indexing status `Indexed` visible on the folder status endpoint.
- Deleting a document removes raw file, markdown, sidecar JSON and vector entries.
