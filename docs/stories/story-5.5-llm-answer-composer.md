---
id: "5.5"
epic: epic-05
title: LLM provider abstraction + answer composer
status: todo
depends: ["5.4", "2.1"]
---

# Story 5.5 — LLM provider abstraction + answer composer

As a user, I get a consolidated answer with `[n]` citation markers; with no LLM configured the
system still answers extractively from retrieved passages.

## Acceptance criteria
- [ ] `services/llm.py: get_llm() -> LLMProvider | None` with `complete(system, user, max_tokens) -> str`. Providers: `anthropic`, `openai`, `azure-openai`, `ollama`, `custom` (OpenAI-compatible) — all via httpx, keys from credential store, model/base_url/temperature from settings. `none` → returns None.
- [ ] `services/answer.py: compose_answer(question, chunks) -> {answer, sources}`: with LLM — prompt includes numbered passages, instructs inline `[n]` markers, answer grounded only in passages; without LLM — extractive answer: top passages grouped by document with `[n]` markers and a notice `"LLM not configured — showing retrieved passages"`.
- [ ] `sources` array mirrors the citation payload (file, folder, date, title, agenda_item, page/slide, excerpt, scores) indexed by marker number.
- [ ] Provider/API errors degrade to extractive answer with a warning field rather than failing the query.

## Tasks
- [ ] LLMProvider protocol + 3 HTTP impls (anthropic, openai-compatible covers openai/azure/ollama/custom)
- [ ] Synthesis prompt + extractive fallback
- [ ] Tests: fallback path; mock-LLM citation passthrough
