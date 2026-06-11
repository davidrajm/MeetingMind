"""Hash registry (raw-data/registry.json) — tracks processed files and their
pipeline status (Pending → Processing → Indexed / Error). Doubles as the
document inventory backing the folder status API."""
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


def upsert(file_hash: str, **fields) -> dict:
    with _lock:
        reg = load()
        entry = reg.get(file_hash, {})
        entry.update(fields)
        entry.setdefault("first_seen", datetime.now(timezone.utc).isoformat())
        entry["updated_at"] = datetime.now(timezone.utc).isoformat()
        reg[file_hash] = entry
        _save(reg)
        return entry


def set_status(file_hash: str, status: str, error: Optional[str] = None) -> None:
    upsert(file_hash, status=status, error=error)


def get(file_hash: str) -> Optional[dict]:
    return load().get(file_hash)


def get_by_source(source: str) -> Optional[tuple[str, dict]]:
    """Find the registry entry for a raw-data relative path."""
    for h, e in load().items():
        if e.get("source") == source:
            return h, e
    return None


def documents_in_folder(slug: str) -> List[dict]:
    return [{"file_hash": h, **e} for h, e in load().items()
            if e.get("folder") == slug]


def retire(file_hash: str) -> None:
    """Drop a registry row without touching files (e.g. hash superseded)."""
    with _lock:
        reg = load()
        if file_hash in reg:
            del reg[file_hash]
            _save(reg)


def remove_document(file_hash: str) -> None:
    """Cascade-delete one document: raw file, markdown, sidecar, vectors, row."""
    entry = get(file_hash)
    if not entry:
        return
    try:
        from services.indexing import delete_document_vectors
        delete_document_vectors(file_hash)
    except Exception as exc:
        log_event(log, "vector_delete_failed", hash=file_hash[:12], error=str(exc))
    for key, root in (("source", paths.RAW_DATA_DIR),):
        if entry.get(key):
            (root / entry[key]).unlink(missing_ok=True)
    if entry.get("md_path"):
        md = Path(entry["md_path"])
        md.unlink(missing_ok=True)
        sidecar = paths.METADATA_DIR / entry.get("folder", "") / (md.stem + ".json")
        sidecar.unlink(missing_ok=True)
    retire(file_hash)
    log_event(log, "document_removed", hash=file_hash[:12],
              file=entry.get("original_file"))
