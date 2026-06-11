"""Module 3 — ChromaDB index service.

Collection 'meetingmind' stores one entry per chunk with deterministic IDs
<doc_hash>:<chunk_index> so re-indexing an unchanged document is a no-op.
The embedding model id is pinned in collection metadata; a mismatch with the
current settings raises IndexModelMismatch (callers prompt for a rebuild).
"""
import os
from pathlib import Path
from typing import List, Optional

import frontmatter

from core import paths
from core.config import get_settings
from core.logging import get_logger, log_event
from services.chunking import chunk_markdown
from services.embeddings import get_embedder

log = get_logger("indexing")

COLLECTION = "meetingmind"


class IndexModelMismatch(RuntimeError):
    pass


_client = None


def _chroma_client():
    global _client
    if _client is None:
        import chromadb
        host = os.environ.get("CHROMA_HOST")
        if host:
            _client = chromadb.HttpClient(host=host,
                                          port=int(os.environ.get("CHROMA_PORT", 8000)))
        else:
            paths.VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
            _client = chromadb.PersistentClient(path=str(paths.VECTOR_STORE_DIR))
    return _client


def _collection(check_model: bool = True):
    embedder_id = get_settings().embedding.model_id
    coll = _chroma_client().get_or_create_collection(
        COLLECTION, metadata={"embedding_model": embedder_id})
    stored = (coll.metadata or {}).get("embedding_model")
    if check_model and stored and stored != embedder_id:
        raise IndexModelMismatch(
            f"Index was built with '{stored}' but settings now use "
            f"'{embedder_id}'. Rebuild the index to continue.")
    return coll


def index_document(md_path: Path, folder_slug: str) -> int:
    """Chunk, embed and upsert one converted document. Returns chunk count."""
    md_path = Path(md_path)
    post = frontmatter.load(md_path)
    doc_hash = post.metadata.get("file_hash", "")
    coll = _collection()

    existing = coll.get(where={"$and": [{"original_doc_hash": doc_hash},
                                        {"knowledge_folder": folder_slug}]},
                        limit=1)
    if existing["ids"]:
        log_event(log, "index_skip_unchanged", file=md_path.name,
                  hash=doc_hash[:12])
        return 0

    # a changed version of the same source file: remove any chunks pointing
    # at the same markdown path before inserting the new hash
    coll.delete(where={"source_md": str(md_path)})

    chunks = chunk_markdown(post.content, post.metadata)
    if not chunks:
        log_event(log, "index_empty_document", file=md_path.name)
        return 0

    themes = post.metadata.get("themes") or []
    meeting_date = str(post.metadata.get("meeting_date") or "")
    base_meta = {
        "source_file": post.metadata.get("original_file") or md_path.name,
        "source_md": str(md_path),
        "knowledge_folder": folder_slug,
        "meeting_date": meeting_date,
        # numeric copy: Chroma $gte/$lte only support numbers
        "meeting_date_int": int(meeting_date.replace("-", "") or 0),
        "meeting_title": post.metadata.get("meeting_title") or "",
        "original_doc_hash": doc_hash,
        "file_type": post.metadata.get("file_type") or "",
        "themes": "," + ",".join(themes) + "," if themes else "",
    }
    embedder = get_embedder()
    vectors = embedder.embed_documents([c.text for c in chunks])
    coll.upsert(
        ids=[f"{folder_slug}:{doc_hash}:{c.chunk_index}" for c in chunks],
        embeddings=vectors,
        documents=[c.text for c in chunks],
        metadatas=[{**base_meta,
                    "agenda_item": c.agenda_item or "",
                    "chunk_index": c.chunk_index,
                    "page_number": c.page_number or 0,
                    "slide_number": c.slide_number or 0}
                   for c in chunks],
    )
    log_event(log, "indexed", file=md_path.name, folder=folder_slug,
              chunks=len(chunks), hash=doc_hash[:12])
    return len(chunks)


def delete_document_vectors(doc_hash: str, folder_slug: Optional[str] = None) -> None:
    where = {"original_doc_hash": doc_hash}
    if folder_slug:
        where = {"$and": [where, {"knowledge_folder": folder_slug}]}
    _collection(check_model=False).delete(where=where)


def delete_folder_vectors(folder_slug: str) -> None:
    _collection(check_model=False).delete(where={"knowledge_folder": folder_slug})


def rebuild_index(folder_slug: Optional[str] = None) -> int:
    """Drop and re-create vectors for one folder or the whole corpus."""
    client = _chroma_client()
    if folder_slug is None:
        try:
            client.delete_collection(COLLECTION)
        except Exception:
            pass
    else:
        delete_folder_vectors(folder_slug)

    total = 0
    roots = ([paths.MARKDOWN_DIR / folder_slug] if folder_slug
             else sorted(p for p in paths.MARKDOWN_DIR.iterdir() if p.is_dir())
             if paths.MARKDOWN_DIR.exists() else [])
    for root in roots:
        for md in sorted(root.glob("*.md")):
            total += index_document(md, root.name)
    log_event(log, "index_rebuilt", folder=folder_slug or "*", chunks=total)
    return total


def index_stats() -> dict:
    coll = _collection(check_model=False)
    n = coll.count()
    docs = set()
    if n:
        got = coll.get(include=["metadatas"], limit=10_000)
        docs = {m.get("original_doc_hash") for m in got["metadatas"]}
    return {"chunks": n, "documents": len(docs),
            "embedding_model": (coll.metadata or {}).get("embedding_model")}
