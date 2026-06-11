"""Embedding provider abstraction (Module 3).

get_embedder() returns the provider selected in settings. sentence-transformers
runs locally (lazy-loaded singleton); openai/cohere/custom go over HTTP with
keys from the credential store.
"""
import threading
from typing import List, Protocol

import httpx

from core.config import get_settings
from services import credential_store as cs


class EmbeddingProviderError(RuntimeError):
    pass


class Embedder(Protocol):
    model_id: str

    def embed_documents(self, texts: List[str]) -> List[List[float]]: ...
    def embed_query(self, text: str) -> List[float]: ...


class SentenceTransformersEmbedder:
    _model = None
    _lock = threading.Lock()

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model_id = f"sentence-transformers:{model_name}"

    def _ensure(self):
        cls = SentenceTransformersEmbedder
        with cls._lock:
            if cls._model is None or getattr(cls._model, "_mm_name", None) != self.model_name:
                try:
                    from sentence_transformers import SentenceTransformer
                except ImportError as exc:
                    raise EmbeddingProviderError(
                        "sentence-transformers is not installed") from exc
                cls._model = SentenceTransformer(self.model_name)
                cls._model._mm_name = self.model_name
        return cls._model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [v.tolist() for v in self._ensure().encode(texts, show_progress_bar=False)]

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]


class OpenAICompatibleEmbedder:
    """OpenAI / custom OpenAI-compatible / Cohere-via-compat embedding APIs."""

    def __init__(self, provider: str, model: str, base_url: str):
        self.provider = provider
        self.model = model
        self.base_url = (base_url or {
            "openai": "https://api.openai.com/v1",
            "cohere": "https://api.cohere.ai/compatibility/v1",
        }.get(provider, "")).rstrip("/")
        if not self.base_url:
            raise EmbeddingProviderError(
                f"No base_url configured for embedding provider '{provider}'")
        self.model_id = f"{provider}:{model}"

    def _key(self) -> str:
        key = cs.get_secret(cs.EMBEDDING_API_KEY)
        if not key:
            raise EmbeddingProviderError(
                "Embedding API key not configured — add it in Settings → Embeddings")
        return key

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        try:
            resp = httpx.post(
                f"{self.base_url}/embeddings",
                headers={"Authorization": f"Bearer {self._key()}"},
                json={"model": self.model, "input": texts},
                timeout=60,
            )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise EmbeddingProviderError(f"Embedding API call failed: {exc}") from exc
        data = sorted(resp.json()["data"], key=lambda d: d["index"])
        return [d["embedding"] for d in data]

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]


def get_embedder() -> Embedder:
    cfg = get_settings().embedding
    if cfg.provider == "sentence-transformers":
        return SentenceTransformersEmbedder(cfg.model)
    if cfg.provider in ("openai", "cohere", "custom"):
        return OpenAICompatibleEmbedder(cfg.provider, cfg.model, cfg.base_url)
    raise EmbeddingProviderError(f"Unknown embedding provider '{cfg.provider}'")
