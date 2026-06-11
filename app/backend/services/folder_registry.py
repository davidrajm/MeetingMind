"""Knowledge Folder registry (config/folders.json) + document status views."""
import json
import re
import shutil
from datetime import datetime, timezone
from typing import Dict, List, Optional

from core import paths
from core.logging import get_logger, log_event

log = get_logger("folders")


class FolderExists(ValueError):
    pass


class FolderNotFound(KeyError):
    pass


def _load() -> Dict[str, dict]:
    if paths.FOLDERS_FILE.exists():
        return json.loads(paths.FOLDERS_FILE.read_text())
    return {}


def _save(folders: Dict[str, dict]) -> None:
    paths.FOLDERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = paths.FOLDERS_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(folders, indent=2))
    tmp.replace(paths.FOLDERS_FILE)


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "folder"


def list_folders() -> List[dict]:
    return sorted(_load().values(), key=lambda f: f["created_at"])


def get_folder(slug: str) -> dict:
    folders = _load()
    if slug not in folders:
        raise FolderNotFound(slug)
    return folders[slug]


def create_folder(name: str, description: str = "") -> dict:
    folders = _load()
    if any(f["name"].lower() == name.lower() for f in folders.values()):
        raise FolderExists(name)
    slug = base = slugify(name)
    n = 2
    while slug in folders:
        slug = f"{base}-{n}"
        n += 1
    folder = {"slug": slug, "name": name, "description": description,
              "created_at": datetime.now(timezone.utc).isoformat()}
    folders[slug] = folder
    _save(folders)
    (paths.RAW_DATA_DIR / slug).mkdir(parents=True, exist_ok=True)
    log_event(log, "folder_created", slug=slug, name=name)
    return folder


def ensure_folder(slug: str, name: Optional[str] = None) -> dict:
    """Register a folder discovered on disk (watched-dir drop without UI)."""
    folders = _load()
    if slug in folders:
        return folders[slug]
    folder = {"slug": slug, "name": name or slug.replace("-", " ").title(),
              "description": "", "created_at": datetime.now(timezone.utc).isoformat()}
    folders[slug] = folder
    _save(folders)
    return folder


def delete_folder(slug: str) -> None:
    """Cascading delete: raw files, markdown, sidecars, registry rows, vectors."""
    folders = _load()
    if slug not in folders:
        raise FolderNotFound(slug)

    from services import registry as reg
    for doc in reg.documents_in_folder(slug):
        reg.remove_document(doc["file_hash"])
    try:
        from services.indexing import delete_folder_vectors
        delete_folder_vectors(slug)
    except Exception as exc:
        log_event(log, "vector_delete_failed", slug=slug, error=str(exc))

    for root in (paths.RAW_DATA_DIR, paths.MARKDOWN_DIR, paths.METADATA_DIR):
        shutil.rmtree(root / slug, ignore_errors=True)

    del folders[slug]
    _save(folders)
    log_event(log, "folder_deleted", slug=slug)
