"""Answer composition: LLM synthesis with [n] citations, or an extractive
fallback when no LLM provider is configured (PRD decision: prototype ships
without an LLM key)."""
from typing import Dict, List

from core.logging import get_logger, log_event
from services.llm import LLMError, get_llm
from services.retrieval import RetrievedChunk

log = get_logger("answer")

SYNTH_SYSTEM = """You are MeetingMind, an assistant answering questions about \
institutional meeting minutes. Answer ONLY from the numbered source passages \
provided. Cite every claim with its passage number in square brackets, e.g. \
[1] or [2][3]. If the passages do not answer the question, say so plainly. \
Be concise and factual; group related findings; mention meeting dates when \
relevant."""


def _sources_payload(chunks: List[RetrievedChunk]) -> List[Dict]:
    return [{
        "n": i + 1,
        "source_file": c.source_file,
        "file_type": c.file_type,
        "knowledge_folder": c.knowledge_folder,
        "meeting_date": c.meeting_date or None,
        "meeting_title": c.meeting_title or None,
        "agenda_item": c.agenda_item or None,
        "page_number": c.page_number,
        "slide_number": c.slide_number,
        "excerpt": c.text,
        "dense_score": round(c.dense_score, 4),
        "rerank_score": round(c.rerank_score, 4) if c.rerank_score is not None else None,
        "doc_id": c.original_doc_hash,
    } for i, c in enumerate(chunks)]


def _extractive_answer(question: str, chunks: List[RetrievedChunk]) -> str:
    lines = ["**LLM not configured — showing the most relevant passages "
             "retrieved for your question.** Configure an LLM provider in "
             "Settings to get synthesised answers.\n"]
    by_doc: Dict[str, List[int]] = {}
    for i, c in enumerate(chunks):
        by_doc.setdefault(c.source_file, []).append(i)
    for doc, idxs in by_doc.items():
        first = chunks[idxs[0]]
        title = first.meeting_title or doc
        date = f" ({first.meeting_date})" if first.meeting_date else ""
        lines.append(f"### {title}{date}")
        for i in idxs:
            c = chunks[i]
            loc = (f", page {c.page_number}" if c.page_number
                   else f", slide {c.slide_number}" if c.slide_number else "")
            section = f"*{c.agenda_item}*{loc}: " if c.agenda_item else ""
            excerpt = c.text if len(c.text) <= 600 else c.text[:600] + "…"
            lines.append(f"- {section}{excerpt} [{i + 1}]")
    return "\n\n".join(lines)


def compose_answer(question: str, chunks: List[RetrievedChunk]) -> Dict:
    if not chunks:
        return {"answer": "No relevant passages were found in the selected "
                          "folders for this question.",
                "sources": [], "warnings": []}

    sources = _sources_payload(chunks)
    warnings: List[str] = []
    llm = None
    try:
        llm = get_llm()
    except LLMError as exc:
        warnings.append(str(exc))

    if llm is not None:
        passages = "\n\n".join(
            f"[{s['n']}] ({s['source_file']}"
            + (f", {s['meeting_date']}" if s["meeting_date"] else "")
            + (f", section: {s['agenda_item']}" if s["agenda_item"] else "")
            + f")\n{s['excerpt']}"
            for s in sources)
        try:
            answer = llm.complete(SYNTH_SYSTEM,
                                  f"Question: {question}\n\nSources:\n\n{passages}")
            return {"answer": answer, "sources": sources, "warnings": warnings}
        except LLMError as exc:
            warnings.append(f"LLM call failed, falling back to extractive "
                            f"answer: {exc}")
            log_event(log, "llm_fallback", error=str(exc))

    return {"answer": _extractive_answer(question, chunks),
            "sources": sources, "warnings": warnings}
