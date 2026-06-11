import json
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core import paths
from services import folder_registry as fr
from services import registry as reg

router = APIRouter(prefix="/api/folders", tags=["folders"])


class CreateFolderRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""


def _folder_stats(slug: str) -> dict:
    docs = reg.documents_in_folder(slug)
    return {
        "document_count": len(docs),
        "indexed_count": sum(1 for d in docs if d.get("status") == "Indexed"),
    }


@router.get("")
def list_folders() -> List[dict]:
    return [{**f, **_folder_stats(f["slug"])} for f in fr.list_folders()]


@router.post("", status_code=201)
def create_folder(body: CreateFolderRequest) -> dict:
    try:
        return {**fr.create_folder(body.name, body.description),
                "document_count": 0, "indexed_count": 0}
    except fr.FolderExists:
        raise HTTPException(409, f"A folder named '{body.name}' already exists")


@router.get("/{slug}/status")
def folder_status(slug: str) -> dict:
    try:
        folder = fr.get_folder(slug)
    except fr.FolderNotFound:
        raise HTTPException(404, f"Unknown folder '{slug}'")

    docs = []
    dates, themes = [], set()
    last_indexed = None
    for d in sorted(reg.documents_in_folder(slug),
                    key=lambda x: x.get("first_seen", "")):
        sidecar = None
        if d.get("md_path"):
            sc_path = paths.METADATA_DIR / slug / (Path(d["md_path"]).stem + ".json")
            if sc_path.exists():
                sidecar = json.loads(sc_path.read_text())
        if sidecar:
            if sidecar.get("meeting_date"):
                dates.append(sidecar["meeting_date"])
            themes.update(sidecar.get("themes") or [])
        if d.get("status") == "Indexed":
            last_indexed = max(last_indexed or "", d.get("updated_at", ""))
        docs.append({
            "doc_id": d["doc_key"],
            "name": d.get("original_file"),
            "file_type": d.get("file_type"),
            "uploaded_at": d.get("first_seen"),
            "page_count": d.get("page_count"),
            "slide_count": d.get("slide_count"),
            "status": d.get("status", "Pending"),
            "error": d.get("error"),
            "warnings": d.get("warnings") or [],
            "needs_ocr": d.get("needs_ocr", False),
            "meeting_date": (sidecar or {}).get("meeting_date"),
            "meeting_title": (sidecar or {}).get("meeting_title"),
        })

    return {
        **folder,
        "documents": docs,
        "knowledge_check": {
            "document_count": len(docs),
            "date_range": {"from": min(dates), "to": max(dates)} if dates else None,
            "themes": sorted(themes),
            "last_indexed_at": last_indexed,
        },
    }


@router.delete("/{slug}", status_code=204)
def delete_folder(slug: str) -> None:
    try:
        fr.delete_folder(slug)
    except fr.FolderNotFound:
        raise HTTPException(404, f"Unknown folder '{slug}'")


@router.delete("/{slug}/documents/{doc_id:path}", status_code=204)
def delete_document(slug: str, doc_id: str) -> None:
    entry = reg.get(doc_id)
    if not entry or entry.get("folder") != slug:
        raise HTTPException(404, "Document not found in this folder")
    reg.remove_document(doc_id)
