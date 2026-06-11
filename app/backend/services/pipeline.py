"""End-to-end processing pipeline for one source file:
convert (Module 1) → extract metadata (Module 2) → index (Module 3),
with status tracking in the hash registry. Crash-safe: every stage updates
the registry atomically, so a restart resumes with unprocessed files."""
from pathlib import Path

from core import paths
from core.logging import get_logger, log_event
from services import registry as reg
from services.ingestion import (SUPPORTED_EXTENSIONS, UnsupportedFileType,
                                convert_file, sha256_file)

log = get_logger("pipeline")


def process_file(src_path: Path, folder_slug: str) -> dict:
    """Run the full pipeline for one file. Returns the registry entry."""
    src_path = Path(src_path)
    rel = str(src_path.relative_to(paths.RAW_DATA_DIR)) \
        if src_path.is_relative_to(paths.RAW_DATA_DIR) else src_path.name

    file_hash = sha256_file(src_path)
    existing = reg.get(file_hash)
    if existing and existing.get("status") == "Indexed":
        log_event(log, "skip_already_indexed", file=src_path.name)
        return {"file_hash": file_hash, **existing, "skipped": True}

    # same path previously processed under a different hash → file changed
    prev = reg.get_by_source(rel)
    if prev and prev[0] != file_hash:
        old_hash, old_entry = prev
        log_event(log, "file_updated_reprocessing", file=src_path.name,
                  old_hash=old_hash[:12], new_hash=file_hash[:12])
        try:
            from services.indexing import delete_document_vectors
            delete_document_vectors(old_hash)
        except Exception as exc:
            log_event(log, "stale_vector_cleanup_failed", error=str(exc))
        reg.retire(old_hash)

    entry = reg.upsert(file_hash, source=rel, folder=folder_slug,
                       original_file=src_path.name,
                       file_type=src_path.suffix.lstrip(".").lower(),
                       status="Processing", error=None)
    try:
        conv = convert_file(src_path, folder_slug)
        reg.upsert(file_hash, md_path=str(conv.md_path),
                   page_count=conv.page_count, slide_count=conv.slide_count,
                   warnings=conv.warnings, needs_ocr=conv.needs_ocr)

        from services.sidecar import process_markdown
        process_markdown(conv.md_path)

        from services.indexing import index_document
        index_document(conv.md_path, folder_slug)

        reg.set_status(file_hash, "Indexed")
        log_event(log, "pipeline_complete", file=src_path.name,
                  folder=folder_slug)
    except Exception as exc:
        reg.set_status(file_hash, "Error", error=str(exc))
        log_event(log, "pipeline_failed", file=src_path.name, error=str(exc))
    return {"file_hash": file_hash, **(reg.get(file_hash) or {})}


def run_batch() -> dict:
    """Process every supported file under raw-data/ not yet indexed."""
    from services.folder_registry import ensure_folder
    counts = {"processed": 0, "skipped": 0, "errors": 0, "unsupported": 0}
    if not paths.RAW_DATA_DIR.exists():
        return counts
    for folder_dir in sorted(p for p in paths.RAW_DATA_DIR.iterdir() if p.is_dir()):
        slug = folder_dir.name
        ensure_folder(slug)
        for f in sorted(folder_dir.iterdir()):
            if not f.is_file() or f.name.startswith("."):
                continue
            if f.suffix.lower() not in SUPPORTED_EXTENSIONS:
                log_event(log, "unsupported_file_skipped", file=f.name,
                          folder=slug, level=30)
                counts["unsupported"] += 1
                continue
            result = process_file(f, slug)
            if result.get("skipped"):
                counts["skipped"] += 1
            elif result.get("status") == "Indexed":
                counts["processed"] += 1
            else:
                counts["errors"] += 1
    log_event(log, "batch_complete", **counts)
    return counts
