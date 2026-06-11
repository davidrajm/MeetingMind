---
id: epic-10
title: Integration Testing & Documentation
status: todo
prd_refs: ["§12 NFR", "Sprint 14"]
---

# Epic 10 — Integration Testing & Documentation

## Goal
Prove the pipeline end-to-end with generated fixture documents (docx/pdf/pptx meeting minutes),
a scripted smoke test (ingest → metadata → index → query → report), and ship a README covering
setup, configuration, operations, and backup/recovery of volumes and the encryption key.

## Stories
| Story | Title |
|-------|-------|
| [10.1](../stories/story-10.1-e2e-smoke.md) | E2E smoke test with fixtures |
| [10.2](../stories/story-10.2-readme-docs.md) | README + module documentation |

## Definition of done
- `python scripts/smoke_test.py` exits 0, exercising every module.
- README enables a new developer to run locally and via Docker without other help.
