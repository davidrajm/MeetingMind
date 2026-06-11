import json
import queue
import threading
import time
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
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


@router.post("/query/stream")
def run_query_stream(body: QueryRequest) -> StreamingResponse:
    """Same as /query but emits Server-Sent Events with pipeline activity:
    model in use, retrieval stages, intermediate candidates, then the final
    answer payload."""
    for slug in body.folder_slugs:
        try:
            fr.get_folder(slug)
        except fr.FolderNotFound:
            raise HTTPException(404, f"Unknown folder '{slug}'")

    f = body.filters or QueryFilters()
    date_range = (f.date_from, f.date_to) if (f.date_from or f.date_to) else None

    events: queue.Queue = queue.Queue()

    def emit(type_: str, **data) -> None:
        events.put({"type": type_, **data})

    def worker() -> None:
        from core.config import get_settings
        t0 = time.perf_counter()
        try:
            s = get_settings()
            emit("start",
                 llm_provider=s.llm.provider,
                 llm_model=s.llm.model if s.llm.provider != "none" else None,
                 mode="llm" if s.llm.provider != "none" else "extractive",
                 embedding_model=s.embedding.model_id,
                 reranker=(s.reranker.model if s.retrieval.use_reranker
                           and s.reranker.provider not in ("none", "") else None),
                 folders=body.folder_slugs)
            chunks = retrieve(body.question, body.folder_slugs,
                              top_k=body.top_k, date_range=date_range,
                              themes=f.themes, use_reranker=body.use_reranker,
                              progress=lambda stage, data: emit(stage, **data))
            if s.llm.provider != "none":
                emit("synthesis", model=f"{s.llm.provider}/{s.llm.model}",
                     passages=len(chunks))
            result = compose_answer(body.question, chunks)
            latency_ms = int((time.perf_counter() - t0) * 1000)
            log_event(log, "query_answered", latency_ms=latency_ms,
                      folders=body.folder_slugs, sources=len(result["sources"]),
                      streamed=True)
            emit("final", **result, latency_ms=latency_ms)
        except IndexModelMismatch as exc:
            emit("error", detail=str(exc), rebuild_required=True)
        except Exception as exc:  # surface anything else as an SSE error
            emit("error", detail=str(exc))
        emit("__done__")

    threading.Thread(target=worker, daemon=True).start()

    def sse():
        while True:
            ev = events.get()
            if ev["type"] == "__done__":
                break
            yield f"data: {json.dumps(ev, default=str)}\n\n"

    return StreamingResponse(sse(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no"})
