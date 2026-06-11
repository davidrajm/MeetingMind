import time
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.logging import get_logger, log_event
from services import folder_registry as fr
from services.answer import compose_answer
from services.indexing import IndexModelMismatch
from services.retrieval import query as retrieve

log = get_logger("query-api")

router = APIRouter(prefix="/api", tags=["query"])


class QueryFilters(BaseModel):
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    themes: Optional[List[str]] = None


class QueryRequest(BaseModel):
    question: str = Field(min_length=2)
    folder_slugs: List[str] = Field(min_length=1)
    filters: Optional[QueryFilters] = None
    top_k: Optional[int] = Field(default=None, ge=1, le=20)
    use_reranker: Optional[bool] = None


@router.post("/query")
def run_query(body: QueryRequest) -> dict:
    for slug in body.folder_slugs:
        try:
            fr.get_folder(slug)
        except fr.FolderNotFound:
            raise HTTPException(404, f"Unknown folder '{slug}'")

    f = body.filters or QueryFilters()
    date_range = (f.date_from, f.date_to) if (f.date_from or f.date_to) else None

    t0 = time.perf_counter()
    try:
        chunks = retrieve(body.question, body.folder_slugs, top_k=body.top_k,
                          date_range=date_range, themes=f.themes,
                          use_reranker=body.use_reranker)
    except IndexModelMismatch as exc:
        raise HTTPException(409, detail={"message": str(exc),
                                         "rebuild_required": True})
    result = compose_answer(body.question, chunks)
    latency_ms = int((time.perf_counter() - t0) * 1000)
    log_event(log, "query_answered", latency_ms=latency_ms,
              folders=body.folder_slugs, sources=len(result["sources"]))
    return {**result, "latency_ms": latency_ms}
