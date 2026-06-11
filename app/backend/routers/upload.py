import re
from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile

from core import paths
from services import folder_registry as fr
from services.ingestion import SUPPORTED_EXTENSIONS, sha256_file
from services.pipeline import process_file
from services import registry as reg

router = APIRouter(prefix="/api/folders", tags=["upload"])

MAX_UPLOAD_BYTES = 100 * 1024 * 1024


def _safe_name(name: str, folder_dir: Path) -> Path:
    base = re.sub(r"[^\w.\- ]", "_", Path(name).name)
    target = folder_dir / base
    n = 2
    while target.exists():
        target = folder_dir / f"{Path(base).stem}-{n}{Path(base).suffix}"
        n += 1
    return target


@router.post("/{slug}/upload")
async def upload_files(slug: str, files: List[UploadFile],
                       background: BackgroundTasks) -> dict:
    try:
        fr.get_folder(slug)
    except fr.FolderNotFound:
        raise HTTPException(404, f"Unknown folder '{slug}'")

    folder_dir = paths.RAW_DATA_DIR / slug
    folder_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for up in files:
        ext = Path(up.filename or "").suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            results.append({"file": up.filename, "status": "rejected",
                            "detail": f"Unsupported type '{ext}'. "
                                      "Supported: .docx, .pdf, .pptx"})
            continue
        data = await up.read()
        if len(data) > MAX_UPLOAD_BYTES:
            results.append({"file": up.filename, "status": "rejected",
                            "detail": "File exceeds 100 MB limit"})
            continue
        target = _safe_name(up.filename, folder_dir)
        target.write_bytes(data)

        file_hash = sha256_file(target)
        key = reg.doc_key(slug, file_hash)
        existing = reg.get(key)
        if existing and existing.get("status") == "Indexed":
            target.unlink()  # duplicate content in this folder — keep original
            results.append({"file": up.filename, "status": "skipped",
                            "detail": "Identical file already indexed in this folder"})
            continue

        reg.upsert(key, file_hash=file_hash,
                   source=str(target.relative_to(paths.RAW_DATA_DIR)),
                   folder=slug, original_file=up.filename,
                   file_type=ext.lstrip("."), status="Pending")
        background.add_task(process_file, target, slug)
        results.append({"file": up.filename, "status": "accepted",
                        "doc_id": key})

    return {"results": results}
