"""Stage-2 cross-encoder re-ranking (depth semantic search)."""
import threading
from typing import List, Optional, Tuple

from core.config import get_settings
from services import credential_store as cs

_model = None
_model_name = None
_lock = threading.Lock()


def _local_scores(query: str, texts: List[str], model_name: str) -> List[float]:
    global _model, _model_name
    with _lock:
        if _model is None or _model_name != model_name:
            from sentence_transformers import CrossEncoder
            _model = CrossEncoder(model_name)
            _model_name = model_name
    return [float(s) for s in _model.predict([(query, t) for t in texts])]


def _cohere_scores(query: str, texts: List[str], model_name: str) -> List[float]:
    import httpx
    key = cs.get_secret(cs.RERANKER_API_KEY)
    if not key:
        raise RuntimeError("Re-ranker API key not configured")
    resp = httpx.post(
        "https://api.cohere.ai/v1/rerank",
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model_name or "rerank-english-v3.0",
              "query": query, "documents": texts},
        timeout=30,
    )
    resp.raise_for_status()
    scores = [0.0] * len(texts)
    for r in resp.json()["results"]:
        scores[r["index"]] = r["relevance_score"]
    return scores


def rerank(query: str, texts: List[str]) -> Optional[List[float]]:
    """Score (query, text) pairs. Returns None when re-ranking is disabled."""
    cfg = get_settings().reranker
    if cfg.provider in ("none", ""):
        return None
    if cfg.provider == "cohere":
        return _cohere_scores(query, texts, cfg.model)
    return _local_scores(query, texts, cfg.model)
