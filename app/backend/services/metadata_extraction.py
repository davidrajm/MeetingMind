"""Module 2 — heuristic metadata extraction + theme detection.

extract() never raises on malformed input; missing fields stay None/empty and
date_confidence records how trustworthy meeting_date is.
"""
import re
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from core.config import get_settings

MONTHS = ("january february march april may june july august september "
          "october november december").split()
_MONTH_RX = "|".join(MONTHS)

DATE_PATTERNS = [
    # 12 March 2025 / 12th March, 2025
    (re.compile(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+({_MONTH_RX})[,.]?\s+(\d{{4}})\b", re.I),
     lambda m: (int(m.group(3)), MONTHS.index(m.group(2).lower()) + 1, int(m.group(1)))),
    # March 12, 2025
    (re.compile(rf"\b({_MONTH_RX})\s+(\d{{1,2}})(?:st|nd|rd|th)?,?\s+(\d{{4}})\b", re.I),
     lambda m: (int(m.group(3)), MONTHS.index(m.group(1).lower()) + 1, int(m.group(2)))),
    # 2025-03-12
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"),
     lambda m: (int(m.group(1)), int(m.group(2)), int(m.group(3)))),
    # 12/03/2025 or 12-03-2025 (day-first)
    (re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b"),
     lambda m: (int(m.group(3)), int(m.group(2)), int(m.group(1)))),
    # March 2025 (no day)
    (re.compile(rf"\b({_MONTH_RX})\s+(\d{{4}})\b", re.I),
     lambda m: (int(m.group(2)), MONTHS.index(m.group(1).lower()) + 1, 1)),
]

ATTENDEE_HEADINGS = re.compile(
    r"^(?:#{1,4}\s*)?(members\s+present|attendees|present|participants)\b.*$",
    re.I | re.M)
AGENDA_HEADINGS = re.compile(
    r"^(?:#{1,4}\s*)?(agenda(?:\s+items?)?|items?\s+for\s+discussion)\b.*$", re.I | re.M)
ACTION_HEADINGS = re.compile(
    r"^(?:#{1,4}\s*)?(action\s+items?|actions?|resolutions?|decisions?\s+taken)\b.*$",
    re.I | re.M)


class MeetingMetadata(BaseModel):
    meeting_date: Optional[str] = None          # ISO yyyy-mm-dd
    date_confidence: str = "none"               # high | low | none
    meeting_title: Optional[str] = None
    venue: Optional[str] = None
    attendees: List[str] = Field(default_factory=list)
    agenda_items: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    themes: List[str] = Field(default_factory=list)
    extraction_method: str = "heuristic"


def _try_date(text: str) -> Optional[str]:
    for rx, build in DATE_PATTERNS:
        m = rx.search(text)
        if m:
            try:
                y, mo, d = build(m)
                return datetime(y, mo, d).strftime("%Y-%m-%d")
            except ValueError:
                continue
    return None


def _section_lines(md_text: str, heading_rx: re.Pattern) -> List[str]:
    """Lines belonging to the first section whose heading matches heading_rx
    (until the next heading or blank-line-separated structural break)."""
    m = heading_rx.search(md_text)
    if not m:
        return []
    rest = md_text[m.end():]
    lines: List[str] = []
    for line in rest.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,6}\s", stripped) or AGENDA_HEADINGS.match(stripped) \
                or ACTION_HEADINGS.match(stripped) or ATTENDEE_HEADINGS.match(stripped):
            break
        if stripped:
            lines.append(stripped)
        elif lines:
            # allow single blank gaps inside lists, stop after the list ended
            continue
    return lines


def _list_items(lines: List[str], plain_lines_ok: bool = False) -> List[str]:
    items = []
    for ln in lines:
        m = re.match(r"^(?:[-*•]\s+|\d+[.)]\s+)(.+)$", ln)
        if m:
            items.append(m.group(1).strip())
    if not items and lines:
        if plain_lines_ok:
            items = [ln for ln in lines if len(ln) > 3]
        elif len(lines) <= 2 and "," in lines[0]:
            # comma-separated single line ("A, B and C")
            items = [p.strip() for p in re.split(r",| and ", " ".join(lines)) if p.strip()]
    return items


def detect_themes(md_text: str) -> List[str]:
    cfg = get_settings().themes
    text = md_text.lower()
    found = []
    for theme, keywords in cfg.taxonomy.items():
        hits = {kw for kw in keywords
                if re.search(rf"(?<!\w){re.escape(str(kw).lower())}(?!\w)", text)}
        if len(hits) >= cfg.min_keyword_hits:
            found.append(theme)
    return sorted(found)


def extract(md_text: str, front_matter: dict) -> MeetingMetadata:
    meta = MeetingMetadata()
    lines = md_text.splitlines()
    head = "\n".join(lines[:30])

    # Title: first H1/H2 that isn't a section heading; else the first non-empty
    # line (MarkItDown renders docx "Title" style as plain text); else filename.
    meta.meeting_title = None
    m = re.search(r"^#{1,2}\s+(.+)$", md_text, re.M)
    if m and not any(rx.match(m.group(1)) for rx in
                     (ATTENDEE_HEADINGS, AGENDA_HEADINGS, ACTION_HEADINGS)):
        meta.meeting_title = m.group(1).strip()
    else:
        first = next((ln.strip().lstrip("# ") for ln in lines if ln.strip()), "")
        if first and len(first) <= 100 and not first.startswith("<!--"):
            meta.meeting_title = first
    if not meta.meeting_title:
        meta.meeting_title = (str(front_matter.get("original_file", "")
                                  ).rsplit(".", 1)[0] or None)

    # Date: explicit "Date:" line > title > head of document
    date_line = re.search(r"^.{0,20}\bdate\b[:\-]\s*(.+)$", head, re.I | re.M)
    date = (_try_date(date_line.group(1)) if date_line else None) \
        or (_try_date(meta.meeting_title or "")) or _try_date(head) or _try_date(md_text)
    if date:
        meta.meeting_date, meta.date_confidence = date, "high"
    else:
        fallback = str(front_matter.get("doc_last_modified", ""))[:10]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", fallback):
            meta.meeting_date, meta.date_confidence = fallback, "low"

    venue = re.search(r"\bvenue\b[:\-]\s*(.+?)(?:\s{2,}|$)", head, re.I | re.M)
    if venue:
        meta.venue = venue.group(1).strip()

    meta.attendees = _list_items(_section_lines(md_text, ATTENDEE_HEADINGS))
    agenda_lines = _section_lines(md_text, AGENDA_HEADINGS)
    meta.agenda_items = _list_items(agenda_lines)
    if not meta.agenda_items:
        # fall back to top-level section headings (skip slide headings)
        meta.agenda_items = [h.strip() for h in
                             re.findall(r"^#{2,3}\s+(?!Slide \d)(.+)$", md_text, re.M)][:12]
    meta.action_items = _list_items(_section_lines(md_text, ACTION_HEADINGS),
                                    plain_lines_ok=True)

    meta.themes = detect_themes(md_text)
    if meta.date_confidence != "high" and not meta.agenda_items:
        meta.extraction_method = "heuristic-low-confidence"
    return meta
