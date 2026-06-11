"""Two-stage retrieval: dense ChromaDB search scoped by folders/date/themes,
then cross-encoder re-ranking down to top_k (PRD §8 depth semantic search)."""
from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple

from core.config import get_settings
from core.logging import get_logger, log_event
from services.embeddings import get_embedder
from services.indexing import _collection
from services.reranker import rerank as rerank_scores

log = get_logger("retrieval")


@dataclass
class RetrievedChunk:
    text: str
    source_file: str
    knowledge_folder: str
    meeting_date: str
    meeting_title: str
    agenda_item: str
    file_type: str
    page_number: Optional[int]
    slide_number: Optional[int]
    chunk_index: int
    original_doc_hash: str
    themes: List[str] = field(default_factory=list)
    dense_score: float = 0.0
    rerank_score: Optional[float] = None


def _build_where(folder_slugs: List[str],
                 date_range: Optional[Tuple[str, str]]) -> dict:
    clauses = [{"knowledge_folder": {"$in": folder_slugs}}]
    if date_range:
        frm, to = date_range
        if frm:
            clauses.append({"meeting_date_int": {"$gte": int(frm.replace("-", ""))}})
        if to:
            clauses.append({"meeting_date_int": {"$lte": int(to.replace("-", ""))}})
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}


def query(text: str,
          folder_slugs: List[str],
          top_k: Optional[int] = None,
          date_range: Optional[Tuple[str, str]] = None,
          themes: Optional[List[str]] = None,
          use_reranker: Optional[bool] = None,
          stage1_candidates: Optional[int] = None,
          progress: Optional[Callable[[str, dict], None]] = None) -> List[RetrievedChunk]:
    notify = progress or (lambda stage, data: None)
    cfg = get_settings().retrieval
    top_k = top_k or cfg.top_k
    n1 = stage1_candidates or cfg.stage1_candidates
    use_rr = cfg.use_reranker if use_reranker is None else use_reranker

    coll = _collection()  # raises IndexModelMismatch when stale
    if coll.count() == 0:
        notify("empty_index", {})
        return []

    embedder = get_embedder()
    notify("embedding", {"model": embedder.model_id})
    qvec = embedder.embed_query(text)
    notify("dense_search", {"candidates_requested": min(n1, coll.count()),
                            "index_chunks": coll.count()})
    res = coll.query(query_embeddings=[qvec], n_results=min(n1, coll.count()),
                     where=_build_where(folder_slugs, date_range),
                     include=["documents", "metadatas", "distances"])

    candidates: List[RetrievedChunk] = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0],
                               res["distances"][0]):
        chunk_themes = [t for t in (meta.get("themes") or "").split(",") if t]
        if themes and not set(themes) & set(chunk_themes):
            continue
        similarity = 1.0 - dist  # cosine distance → similarity
        if cfg.similarity_threshold and similarity < cfg.similarity_threshold:
            continue
        candidates.append(RetrievedChunk(
            text=doc,
            source_file=meta.get("source_file", ""),
            knowledge_folder=meta.get("knowledge_folder", ""),
            meeting_date=meta.get("meeting_date", ""),
            meeting_title=meta.get("meeting_title", ""),
            agenda_item=meta.get("agenda_item", ""),
            file_type=meta.get("file_type", ""),
            page_number=meta.get("page_number") or None,
            slide_number=meta.get("slide_number") or None,
            chunk_index=meta.get("chunk_index", 0),
            original_doc_hash=meta.get("original_doc_hash", ""),
            themes=chunk_themes,
            dense_score=similarity,
        ))

    notify("dense_results", {"items": [
        {"source_file": c.source_file, "meeting_date": c.meeting_date,
         "agenda_item": c.agenda_item, "score": round(c.dense_score, 3)}
        for c in candidates]})

    if use_rr and candidates:
        notify("rerank", {"model": get_settings().reranker.model,
                          "candidates": len(candidates)})
        scores = rerank_scores(text, [c.text for c in candidates])
        if scores is not None:
            for c, s in zip(candidates, scores):
                c.rerank_score = s
            candidates.sort(key=lambda c: c.rerank_score, reverse=True)

    result = candidates[:top_k]
    notify("selected", {"items": [
        {"source_file": c.source_file, "meeting_date": c.meeting_date,
         "score": round(c.rerank_score if c.rerank_score is not None
                        else c.dense_score, 3)}
        for c in result]})
    log_event(log, "query", q=text[:80], folders=folder_slugs,
              stage1=len(candidates), returned=len(result), reranked=use_rr)
    return result
