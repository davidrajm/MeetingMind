"""Typed settings backed by config/settings.yaml.

get_settings() is cached; call reload_settings() after writes. save_settings()
persists and invalidates the cache so changes take effect without restart."""
import shutil
import threading
from typing import Any, Dict, List, Optional

import yaml
from pydantic import BaseModel, Field

from core import paths


class ChunkingConfig(BaseModel):
    chunk_size_tokens: int = 512
    chunk_overlap_tokens: int = 64
    heading_boundary: bool = True


class RetrievalConfig(BaseModel):
    stage1_candidates: int = 20
    top_k: int = 5
    similarity_threshold: float = 0.0
    use_reranker: bool = True


class LLMConfig(BaseModel):
    provider: str = "none"
    model: str = "claude-sonnet-4-6"
    base_url: str = ""
    max_tokens: int = 2048
    temperature: float = 0.2


class EmbeddingConfig(BaseModel):
    provider: str = "sentence-transformers"
    model: str = "sentence-transformers/all-MiniLM-L6-v2"
    base_url: str = ""

    @property
    def model_id(self) -> str:
        return f"{self.provider}:{self.model}"


class RerankerConfig(BaseModel):
    provider: str = "local"
    model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"


class OCRConfig(BaseModel):
    provider: str = "none"
    endpoint: str = ""


# Source of truth for the seed taxonomy (PRD §7): used whenever settings.yaml
# must be created from scratch (fresh Docker config volume, missing file).
DEFAULT_TAXONOMY: Dict[str, List[str]] = {
    "sustainability": ["sustainability", "sustainable", "carbon", "green campus",
                       "energy", "environment", "SDG", "recycling", "climate"],
    "accreditation": ["accreditation", "NAAC", "NBA", "ABET", "quality assurance",
                      "IQAC", "audit", "compliance"],
    "ranking": ["ranking", "NIRF", "QS", "THE", "times higher", "rank",
                "world university"],
    "faculty-development": ["faculty development", "FDP", "training", "workshop",
                            "upskilling", "mentoring"],
    "research": ["research", "publication", "patent", "grant", "h-index",
                 "scopus", "journal", "funding"],
    "infrastructure": ["infrastructure", "building", "laboratory", "equipment",
                       "renovation", "facilities", "maintenance"],
    "finance": ["budget", "finance", "expenditure", "procurement", "funds",
                "audit", "sanction"],
    "governance": ["governance", "policy", "statute", "committee", "bylaw",
                   "council", "regulation"],
}


class ThemesConfig(BaseModel):
    min_keyword_hits: int = 2
    taxonomy: Dict[str, List[str]] = Field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_TAXONOMY.items()})


class Settings(BaseModel):
    schema_version: int = 1
    log_level: str = "INFO"
    chunking: ChunkingConfig = Field(default_factory=ChunkingConfig)
    retrieval: RetrievalConfig = Field(default_factory=RetrievalConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    reranker: RerankerConfig = Field(default_factory=RerankerConfig)
    ocr: OCRConfig = Field(default_factory=OCRConfig)
    themes: ThemesConfig = Field(default_factory=ThemesConfig)


_lock = threading.Lock()
_cached: Optional[Settings] = None


def _seed_if_missing() -> None:
    if not paths.SETTINGS_FILE.exists():
        paths.SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        if paths.DEFAULT_SETTINGS_FILE.exists() and paths.DEFAULT_SETTINGS_FILE != paths.SETTINGS_FILE:
            shutil.copy(paths.DEFAULT_SETTINGS_FILE, paths.SETTINGS_FILE)
        else:
            paths.SETTINGS_FILE.write_text(yaml.safe_dump(Settings().model_dump()))


def get_settings() -> Settings:
    global _cached
    with _lock:
        if _cached is None:
            _seed_if_missing()
            raw = yaml.safe_load(paths.SETTINGS_FILE.read_text()) or {}
            _cached = Settings.model_validate(raw)
        return _cached


def reload_settings() -> Settings:
    global _cached
    with _lock:
        _cached = None
    return get_settings()


def save_settings(updates: Dict[str, Any]) -> Settings:
    """Deep-merge updates into the current settings and persist to YAML."""
    current = get_settings().model_dump()

    def merge(dst: Dict[str, Any], src: Dict[str, Any]) -> Dict[str, Any]:
        for k, v in src.items():
            # taxonomy is replaced atomically so themes/keywords can be removed
            if isinstance(v, dict) and isinstance(dst.get(k), dict) and k != "taxonomy":
                merge(dst[k], v)
            else:
                dst[k] = v
        return dst

    merged = Settings.model_validate(merge(current, updates))
    tmp = paths.SETTINGS_FILE.with_suffix(".yaml.tmp")
    tmp.write_text(yaml.safe_dump(merged.model_dump(), sort_keys=False))
    tmp.replace(paths.SETTINGS_FILE)
    return reload_settings()
