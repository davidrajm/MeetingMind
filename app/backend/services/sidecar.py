"""Module 2 output stage: persist extracted metadata as sidecar JSON and
enrich the Markdown front-matter. Falls back to LLM extraction for
unstructured documents when an LLM provider is configured."""
import json
from datetime import datetime, timezone
from pathlib import Path

import frontmatter

from core import paths
from core.logging import get_logger, log_event
from services.metadata_extraction import MeetingMetadata, extract

log = get_logger("metadata")

SCHEMA_VERSION = 1


def _llm_fallback(md_text: str, heuristic: MeetingMetadata) -> MeetingMetadata:
    """Try LLM-based extraction when heuristics look weak; keep heuristics on
    any failure or when no provider is configured."""
    try:
        from services.llm import extract_metadata_llm
        llm_meta = extract_metadata_llm(md_text)
    except Exception as exc:  # provider missing, API error, bad JSON…
        log_event(log, "llm_extraction_unavailable", reason=str(exc))
        return heuristic
    if llm_meta is None:
        return heuristic
    merged = heuristic.model_copy()
    for field in ("meeting_date", "meeting_title", "venue"):
        if getattr(llm_meta, field):
            setattr(merged, field, getattr(llm_meta, field))
    for field in ("attendees", "agenda_items", "action_items"):
        if getattr(llm_meta, field):
            setattr(merged, field, getattr(llm_meta, field))
    merged.extraction_method = "llm"
    if merged.meeting_date:
        merged.date_confidence = "high"
    return merged


def process_markdown(md_path: Path) -> MeetingMetadata:
    """Extract metadata for one converted document; write sidecar + enrich md."""
    post = frontmatter.load(md_path)
    meta = extract(post.content, post.metadata)
    if meta.extraction_method == "heuristic-low-confidence":
        meta = _llm_fallback(post.content, meta)

    folder = post.metadata.get("knowledge_folder", "unknown")
    sidecar = {
        "schema_version": SCHEMA_VERSION,
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        **meta.model_dump(),
        "knowledge_folder": folder,
        "original_doc": {
            "filename": post.metadata.get("original_file"),
            "sha256": post.metadata.get("file_hash"),
        },
        "file_type": post.metadata.get("file_type"),
        "page_count": post.metadata.get("page_count"),
        "slide_count": post.metadata.get("slide_count"),
    }
    out_dir = paths.METADATA_DIR / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    sidecar_path = out_dir / (md_path.stem + ".json")
    tmp = sidecar_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(sidecar, indent=2, default=str))
    tmp.replace(sidecar_path)

    post.metadata.update({
        "meeting_date": meta.meeting_date,
        "meeting_title": meta.meeting_title,
        "themes": meta.themes,
        "extraction_method": meta.extraction_method,
    })
    md_path.write_text(frontmatter.dumps(post) + "\n")

    log_event(log, "metadata_extracted", file=md_path.name, folder=folder,
              date=meta.meeting_date, themes=meta.themes,
              method=meta.extraction_method)
    return meta
