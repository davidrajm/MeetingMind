"""Heading-aware chunker (Module 3, stage 0).

Splits Markdown into ~chunk_size_tokens chunks with overlap, never crossing a
heading boundary (configurable). Tracks the nearest heading (agenda item) and
PDF page / PPTX slide numbers for every chunk. Token counts use the standard
~4 chars/token heuristic to avoid a tokenizer dependency.
"""
import re
from dataclasses import dataclass
from typing import List, Optional

from core.config import get_settings

PAGE_RX = re.compile(r"<!--\s*page\s+(\d+)\s*-->")
SLIDE_RX = re.compile(r"^##\s+Slide\s+(\d+)\s*—\s*(.*)$")
HEADING_RX = re.compile(r"^(#{1,6})\s+(.+)$")


@dataclass
class Chunk:
    text: str
    chunk_index: int
    agenda_item: Optional[str]
    page_number: Optional[int]
    slide_number: Optional[int]
    start_offset: int


def _tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _atomic_units(text: str, max_chars: int) -> List[str]:
    """Break text into units no larger than max_chars: paragraphs, then
    sentences, then fixed character windows as a last resort."""
    units: List[str] = []
    for para in re.split(r"\n\n+", text):
        if len(para) <= max_chars:
            units.append(para)
            continue
        for sent in re.split(r"(?<=[.!?])\s+", para):
            if len(sent) <= max_chars:
                units.append(sent)
            else:
                units.extend(sent[i:i + max_chars]
                             for i in range(0, len(sent), max_chars))
    return [u for u in units if u.strip()]


def _split_long(text: str, max_tokens: int, overlap_tokens: int) -> List[str]:
    """Greedy packing of paragraph/sentence units up to max_tokens, with a
    character-level overlap carried between consecutive chunks."""
    if _tokens(text) <= max_tokens:
        return [text]
    max_chars = max_tokens * 4
    overlap_chars = overlap_tokens * 4

    chunks, current = [], ""
    for unit in _atomic_units(text, max_chars):
        candidate = (current + "\n\n" + unit).strip() if current else unit
        if current and len(candidate) > max_chars:
            chunks.append(current)
            tail = current[-overlap_chars:] if overlap_chars else ""
            current = (tail + "\n\n" + unit).strip()
            if len(current) > max_chars + overlap_chars:
                current = unit  # unit ~ max_chars; drop overlap rather than overflow
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def chunk_markdown(md_text: str, front_matter: dict) -> List[Chunk]:
    cfg = get_settings().chunking

    # sections: (heading, page, slide, lines)
    sections: List[dict] = [{"heading": None, "page": None, "slide": None, "lines": [],
                             "offset": 0}]
    page = None
    slide = None
    offset = 0
    for line in md_text.splitlines(keepends=True):
        stripped = line.strip()
        pm = PAGE_RX.search(stripped)
        sm = SLIDE_RX.match(stripped)
        hm = HEADING_RX.match(stripped)
        if pm:
            # page break: new section inheriting the current heading
            page = int(pm.group(1))
            sections.append({"heading": sections[-1]["heading"], "page": page,
                             "slide": slide, "lines": [], "offset": offset})
        elif sm:
            slide = int(sm.group(1))
            sections.append({"heading": sm.group(2).strip(), "page": page,
                             "slide": slide, "lines": [], "offset": offset})
        elif hm and cfg.heading_boundary:
            sections.append({"heading": hm.group(2).strip(), "page": page,
                             "slide": slide, "lines": [], "offset": offset})
        else:
            sections[-1]["lines"].append(line)
        offset += len(line)

    chunks: List[Chunk] = []
    idx = 0
    for sec in sections:
        body = "".join(sec["lines"]).strip()
        body = PAGE_RX.sub("", body).strip()
        if not body and not sec["heading"]:
            continue
        text_base = (f"{sec['heading']}\n\n{body}" if sec["heading"] and body
                     else (body or ""))
        if not text_base:
            continue
        for piece in _split_long(text_base, cfg.chunk_size_tokens,
                                 cfg.chunk_overlap_tokens):
            piece = piece.strip()
            if len(piece) < 20:  # skip noise fragments
                continue
            chunks.append(Chunk(text=piece, chunk_index=idx,
                                agenda_item=sec["heading"],
                                page_number=sec["page"], slide_number=sec["slide"],
                                start_offset=sec["offset"]))
            idx += 1
    return chunks
