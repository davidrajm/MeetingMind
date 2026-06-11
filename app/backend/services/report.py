"""Findings report generator (PRD §9.3).

Retrieves a wide passage set for the topic, then synthesises the five report
sections via LLM when configured, else assembles them extractively from
retrieval metadata (timeline/grouping/recurrence are computed, not generated).
"""
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple

from core import paths
from core.logging import get_logger, log_event
from services.llm import LLMError, get_llm
from services.retrieval import RetrievedChunk, query

log = get_logger("report")

WIDE_STAGE1 = 50
WIDE_TOP_K = 20

REPORT_SYSTEM = """You are MeetingMind, writing a formal findings report from \
meeting-minute excerpts. Use ONLY the numbered source passages. Cite every \
point with [n]. Structure the report in Markdown with exactly these sections:
## Executive Summary
## Detailed Findings
## Timeline of Discussions
## Recurring Points
## Gaps & Unanswered Items
Detailed Findings groups points by theme or agenda item. Timeline lists \
meetings chronologically with dates. Recurring Points covers topics appearing \
in three or more meetings. Gaps lists items raised without a recorded \
resolution. Be precise and institutional in tone."""


@dataclass
class ReportResult:
    report_md: str
    report_path: Path
    report_id: str
    sources: List[dict]


def _sources_block(chunks: List[RetrievedChunk]) -> Tuple[str, List[dict]]:
    sources = []
    lines = []
    for i, c in enumerate(chunks):
        n = i + 1
        loc = (f", page {c.page_number}" if c.page_number
               else f", slide {c.slide_number}" if c.slide_number else "")
        sources.append({
            "n": n, "source_file": c.source_file, "meeting_date": c.meeting_date,
            "meeting_title": c.meeting_title, "agenda_item": c.agenda_item,
            "location": loc.strip(", "), "file_type": c.file_type,
        })
        lines.append(f"[{n}] ({c.source_file}, {c.meeting_date or 'date unknown'}"
                     f"{', § ' + c.agenda_item if c.agenda_item else ''}{loc})\n{c.text}")
    return "\n\n".join(lines), sources


def _appendix(sources: List[dict]) -> str:
    rows = ["", "---", "", "## Sources", ""]
    for s in sources:
        loc = f", {s['location']}" if s["location"] else ""
        sec = f", § {s['agenda_item']}" if s["agenda_item"] else ""
        rows.append(f"- **[{s['n']}]** {s['source_file']} — "
                    f"{s['meeting_title'] or 'untitled meeting'}"
                    f" ({s['meeting_date'] or 'date unknown'}){sec}{loc}")
    return "\n".join(rows)


def _extractive_report(topic: str, chunks: List[RetrievedChunk],
                       sources: List[dict]) -> str:
    by_meeting = defaultdict(list)   # (date, title) -> [idx]
    by_theme = defaultdict(list)     # theme -> [idx]
    for i, c in enumerate(chunks):
        by_meeting[(c.meeting_date or "?", c.meeting_title or c.source_file)].append(i)
        for t in (c.themes or ["untagged"]):
            by_theme[t].append(i)

    out = [f"# Findings Report — {topic}",
           f"*Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} "
           f"· extractive mode (no LLM configured) · {len(chunks)} passages from "
           f"{len(by_meeting)} meetings*", ""]

    out += ["## Executive Summary", "",
            f"This report compiles all passages relevant to **{topic}** across "
            f"{len(by_meeting)} meeting(s) spanning "
            f"{min(d for d, _ in by_meeting)} to {max(d for d, _ in by_meeting)}. "
            "An LLM provider is not configured, so findings are presented as "
            "organised source extracts rather than narrative synthesis.", ""]

    out += ["## Detailed Findings", ""]
    for theme in sorted(by_theme):
        out.append(f"### {theme}")
        seen = set()
        for i in by_theme[theme]:
            if i in seen:
                continue
            seen.add(i)
            c = chunks[i]
            excerpt = c.text if len(c.text) <= 400 else c.text[:400] + "…"
            out.append(f"- {excerpt} [{i + 1}]")
        out.append("")

    out += ["## Timeline of Discussions", ""]
    for (date, title) in sorted(by_meeting):
        idxs = by_meeting[(date, title)]
        cites = "".join(f"[{i + 1}]" for i in idxs)
        out.append(f"- **{date}** — {title} ({len(idxs)} relevant passage(s)) {cites}")
    out.append("")

    out += ["## Recurring Points", ""]
    recurring = [(t, idxs) for t, idxs in by_theme.items()
                 if len({chunks[i].original_doc_hash for i in idxs}) >= 3]
    if recurring:
        for t, idxs in recurring:
            meetings = len({chunks[i].original_doc_hash for i in idxs})
            out.append(f"- **{t}** discussed across {meetings} meetings "
                       + "".join(f"[{i + 1}]" for i in idxs[:6]))
    else:
        out.append("*No topic appears in three or more of the retrieved meetings.*")
    out.append("")

    out += ["## Gaps & Unanswered Items", ""]
    gap_rx = re.compile(r"\b(no resolution|deferred|pending|unresolved|"
                        r"no decision|postponed|to be discussed)\b", re.I)
    gaps = [(i, c) for i, c in enumerate(chunks) if gap_rx.search(c.text)]
    if gaps:
        for i, c in gaps:
            sent = next((s for s in re.split(r"(?<=[.!?])\s+", c.text)
                         if gap_rx.search(s)), c.text[:200])
            out.append(f"- {sent.strip()} [{i + 1}]")
    else:
        out.append("*No explicitly unresolved items detected in the retrieved "
                   "passages (heuristic scan).*")

    return "\n".join(out)


def build_report(topic: str, folder_slugs: List[str],
                 date_range: Optional[Tuple[str, str]] = None,
                 themes: Optional[List[str]] = None) -> ReportResult:
    chunks = query(topic, folder_slugs, top_k=WIDE_TOP_K,
                   date_range=date_range, themes=themes,
                   stage1_candidates=WIDE_STAGE1)
    if not chunks:
        raise ValueError("No relevant passages found for this topic in the "
                         "selected folders")

    passages, sources = _sources_block(chunks)
    md: Optional[str] = None
    llm = None
    try:
        llm = get_llm()
    except LLMError:
        pass
    if llm is not None:
        try:
            body = llm.complete(REPORT_SYSTEM,
                                f"Topic: {topic}\n\nSources:\n\n{passages}",
                                max_tokens=4096)
            md = f"# Findings Report — {topic}\n\n{body}"
        except LLMError as exc:
            log_event(log, "report_llm_fallback", error=str(exc))
    if md is None:
        md = _extractive_report(topic, chunks, sources)
    md += _appendix(sources)

    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:60] or "report"
    report_id = f"{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}-{slug}"
    paths.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = paths.REPORTS_DIR / f"{report_id}.md"
    report_path.write_text(md)
    log_event(log, "report_generated", id=report_id, passages=len(chunks),
              folders=folder_slugs)
    return ReportResult(report_md=md, report_path=report_path,
                        report_id=report_id, sources=sources)


def markdown_to_pdf(md_text: str) -> bytes:
    """Render Markdown to PDF via weasyprint. Raises RuntimeError if the
    system libraries aren't available (macOS dev without pango)."""
    try:
        import markdown as md_lib
        from weasyprint import HTML
    except Exception as exc:
        raise RuntimeError("PDF export requires weasyprint (available in the "
                           "Docker deployment)") from exc
    html_body = md_lib.markdown(md_text, extensions=["tables"])
    css = ("body{font-family:Helvetica,Arial,sans-serif;font-size:11pt;"
           "margin:2cm} h1{color:#312e81} h2{border-bottom:1px solid #ddd;"
           "padding-bottom:4px} blockquote{color:#555;border-left:3px solid "
           "#a5b4fc;margin-left:0;padding-left:10px}")
    return HTML(string=f"<style>{css}</style>{html_body}").write_pdf()
