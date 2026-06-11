"""Hash registry (raw-data/registry.json) — tracks processed files and their
pipeline status (Pending → Processing → Indexed / Error). Doubles as the
document inventory backing the folder status API.

Entries are keyed by "<folder_slug>:<sha256>" so the same document content can
live in multiple Knowledge Folders independently; dedupe is per-folder."""
import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from core import paths
from core.logging import get_logger, log_event

log = get_logger("registry")
_lock = threading.Lock()


def load() -> Dict[str, dict]:
    if paths.REGISTRY_FILE.exists():
        return json.loads(paths.REGISTRY_FILE.read_text())
    return {}


def _save(reg: Dict[str, dict]) -> None:
    paths.REGISTRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = paths.REGISTRY_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, indent=2))
    tmp.replace(paths.REGISTRY_FILE)


def doc_key(folder_slug: str, file_hash: str) -> str:
    return f"{folder_slug}:{file_hash}"


def upsert(key: str, **fields) -> dict:
    with _lock:
        reg = load()
        entry = reg.get(key, {})
        entry.update(fields)
        entry.setdefault("first_seen", datetime.now(timezone.utc).isoformat())
        entry["updated_at"] = datetime.now(timezone.utc).isoformat()
        reg[key] = entry
        _save(reg)
        return entry


def set_status(key: str, status: str, error: Optional[str] = None) -> None:
    upsert(key, status=status, error=error)


def get(key: str) -> Optional[dict]:
    return load().get(key)


def get_by_source(source: str) -> Optional[tuple[str, dict]]:
    """Find the registry entry for a raw-data relative path."""
    for k, e in load().items():
        if e.get("source") == source:
            return k, e
    return None


def documents_in_folder(slug: str) -> List[dict]:
    return [{"doc_key": k, **e} for k, e in load().items()
            if e.get("folder") == slug]


def retire(key: str) -> None:
    """Drop a registry row without touching files (e.g. hash superseded)."""
    with _lock:
        reg = load()
        if key in reg:
            del reg[key]
            _save(reg)


def remove_document(key: str) -> None:
    """Cascade-delete one document: raw file, markdown, sidecar, vectors, row."""
    entry = get(key)
    if not entry:
        return
    try:
        from services.indexing import delete_document_vectors
        delete_document_vectors(entry.get("file_hash", ""),
                                entry.get("folder"))
    except Exception as exc:
        log_event(log, "vector_delete_failed", key=key[:30], error=str(exc))
    if entry.get("source"):
        (paths.RAW_DATA_DIR / entry["source"]).unlink(missing_ok=True)
    if entry.get("md_path"):
        md = Path(entry["md_path"])
        md.unlink(missing_ok=True)
        sidecar = paths.METADATA_DIR / entry.get("folder", "") / (md.stem + ".json")
        sidecar.unlink(missing_ok=True)
    retire(key)
    log_event(log, "document_removed", key=key[:30],
              file=entry.get("original_file"))
