"""MeetingMind RAG — FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core import paths
from core.config import get_settings
from core.logging import get_logger, log_event

log = get_logger("api")

VERSION = "2.0.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    paths.ensure_dirs()
    log_event(log, "startup", version=VERSION)
    yield


app = FastAPI(title="MeetingMind RAG", version=VERSION, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import folders  # noqa: E402
app.include_router(folders.router)

# Routers land as their stories complete; guarded so the app always boots.
for _mod_name in ("upload", "query", "settings", "reports"):
    try:
        _mod = __import__(f"routers.{_mod_name}", fromlist=["router"])
        app.include_router(_mod.router)
    except ImportError:
        pass


@app.get("/api/health")
def health() -> dict:
    from services import registry as reg
    entries = reg.load().values()
    index_stats = {"chunks": None, "documents": None,
                   "embedding_model": get_settings().embedding.model_id}
    try:
        from services.indexing import index_stats as _stats
        index_stats.update(_stats())
    except Exception:
        pass
    last = max((e.get("updated_at", "") for e in entries), default=None)
    return {"status": "ok", "version": VERSION, "index": index_stats,
            "documents_tracked": len(entries), "last_ingestion_at": last}
