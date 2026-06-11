import time
from typing import Any, Dict, Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel

from core.config import get_settings, save_settings
from core.logging import get_logger, log_event
from services import credential_store as cs

log = get_logger("settings-api")

router = APIRouter(prefix="/api/settings", tags=["settings"])

SECRET_FIELDS = {
    "llm": cs.LLM_API_KEY,
    "embedding": cs.EMBEDDING_API_KEY,
    "reranker": cs.RERANKER_API_KEY,
    "ocr": cs.OCR_API_KEY,
}


class SettingsUpdate(BaseModel):
    config: Optional[Dict[str, Any]] = None     # merged into settings.yaml
    secrets: Optional[Dict[str, str]] = None    # {"llm": "sk-...", ...}


class TestConnectionRequest(BaseModel):
    provider_group: str  # llm | embedding | reranker | ocr


@router.get("")
def get_settings_view() -> dict:
    s = get_settings().model_dump()
    configured = cs.list_secret_names()
    s["secrets"] = {
        group: {"configured": name in configured,
                "masked": "••••••••" if name in configured else None}
        for group, name in SECRET_FIELDS.items()
    }
    return s


@router.post("")
def update_settings(body: SettingsUpdate) -> dict:
    requires_reindex = False
    if body.config:
        before = get_settings().embedding.model_id
        if any(k in body.config for k in ("schema_version",)):
            raise HTTPException(422, "schema_version is read-only")
        merged = save_settings(body.config)
        requires_reindex = merged.embedding.model_id != before
        log_event(log, "settings_updated", keys=list(body.config))
    if body.secrets:
        try:
            for group, value in body.secrets.items():
                if group not in SECRET_FIELDS:
                    raise HTTPException(422, f"Unknown secret group '{group}'")
                if value:
                    cs.set_secret(SECRET_FIELDS[group], value)
                else:
                    cs.delete_secret(SECRET_FIELDS[group])
        except cs.MasterKeyMissing as exc:
            raise HTTPException(500, str(exc))
    return {**get_settings_view(), "requires_reindex": requires_reindex}


OPENAI_COMPAT_BASE_URLS = {
    "openai": "https://api.openai.com/v1",
    "kimi": "https://api.moonshot.ai/v1",
    "kimchi": "https://llm.kimchi.dev/openai/v1",
    "ollama": "http://localhost:11434/v1",
}


@router.get("/llm-models")
def list_llm_models(provider: Optional[str] = None,
                    base_url: Optional[str] = None) -> dict:
    """Live model catalog for a provider (defaults to the configured one), so
    the UI can offer a dropdown instead of free-text model names."""
    import httpx
    provider = provider or get_settings().llm.provider
    key = cs.get_secret(cs.LLM_API_KEY)

    if provider in ("none", ""):
        return {"models": [], "detail": "No LLM provider selected"}

    try:
        if provider == "anthropic":
            if not key:
                return {"models": [], "detail": "Add the API key first to load the catalog"}
            r = httpx.get("https://api.anthropic.com/v1/models",
                          headers={"x-api-key": key,
                                   "anthropic-version": "2023-06-01"},
                          timeout=20)
            r.raise_for_status()
            return {"models": sorted(m.get("id", "")
                                     for m in r.json().get("data", []))}

        url = (base_url or OPENAI_COMPAT_BASE_URLS.get(provider, "")).rstrip("/")
        if not url:
            return {"models": [], "detail": "Set the Base URL to load the catalog"}
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        r = httpx.get(f"{url}/models", headers=headers, timeout=20)
        r.raise_for_status()
        return {"models": sorted(m.get("id", "")
                                 for m in r.json().get("data", []))}
    except Exception as exc:
        return {"models": [], "detail": str(exc)}


@router.post("/rebuild-index")
def rebuild(background: BackgroundTasks) -> dict:
    from services.indexing import rebuild_index
    background.add_task(rebuild_index, None)
    return {"status": "rebuild started"}


@router.post("/test-connection")
def test_connection(body: TestConnectionRequest) -> dict:
    t0 = time.perf_counter()
    try:
        if body.provider_group == "llm":
            from services.llm import get_llm
            llm = get_llm()
            if llm is None:
                return {"ok": False, "detail": "LLM provider is set to 'none'"}
            # generous budget: thinking models burn tokens on reasoning first
            reply = llm.complete("Reply with the single word: ok", "ping",
                                 max_tokens=256)
            detail = f"replied: {reply.strip()[:40] or '(empty response)'}"
        elif body.provider_group == "embedding":
            from services.embeddings import get_embedder
            vec = get_embedder().embed_query("connection test")
            detail = f"embedding dim {len(vec)}"
        elif body.provider_group == "reranker":
            from services.reranker import rerank
            scores = rerank("test", ["test passage"])
            if scores is None:
                return {"ok": False, "detail": "Re-ranker is disabled"}
            detail = f"score {scores[0]:.3f}"
        elif body.provider_group == "ocr":
            cfg = get_settings().ocr
            if cfg.provider == "none":
                return {"ok": False, "detail": "OCR provider is set to 'none'"}
            if not cs.get_secret(cs.OCR_API_KEY):
                return {"ok": False, "detail": "OCR API key not configured"}
            detail = "key present (no probe implemented for this provider)"
        else:
            raise HTTPException(422, f"Unknown provider group '{body.provider_group}'")
    except HTTPException:
        raise
    except Exception as exc:
        return {"ok": False, "detail": str(exc),
                "latency_ms": int((time.perf_counter() - t0) * 1000)}
    return {"ok": True, "detail": detail,
            "latency_ms": int((time.perf_counter() - t0) * 1000)}
