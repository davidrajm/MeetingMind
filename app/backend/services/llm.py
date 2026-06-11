"""LLM provider abstraction (Module 5 consumer).

get_llm() returns None when provider is 'none' — callers must degrade
gracefully (extractive answers / heuristic metadata)."""
import json
import re
from typing import Optional, Protocol

import httpx

from core.config import get_settings
from services import credential_store as cs


class LLMError(RuntimeError):
    pass


class LLMProvider(Protocol):
    def complete(self, system: str, user: str,
                 max_tokens: int | None = None) -> str: ...


class AnthropicProvider:
    def __init__(self, model: str, base_url: str, temperature: float,
                 default_max_tokens: int = 2048):
        self.model = model
        self.base_url = (base_url or "https://api.anthropic.com").rstrip("/")
        self.temperature = temperature
        self.default_max_tokens = default_max_tokens

    def complete(self, system: str, user: str,
                 max_tokens: int | None = None) -> str:
        max_tokens = max_tokens or self.default_max_tokens
        key = cs.get_secret(cs.LLM_API_KEY)
        if not key:
            raise LLMError("LLM API key not configured — add it in Settings → LLM")
        try:
            resp = httpx.post(
                f"{self.base_url}/v1/messages",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                json={"model": self.model, "max_tokens": max_tokens,
                      "temperature": self.temperature, "system": system,
                      "messages": [{"role": "user", "content": user}]},
                timeout=120,
            )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMError(f"Anthropic API call failed: {exc}") from exc
        return "".join(b.get("text", "") for b in resp.json()["content"])


class OpenAICompatibleProvider:
    """openai, azure-openai (with base_url), ollama, custom."""

    def __init__(self, provider: str, model: str, base_url: str,
                 temperature: float, default_max_tokens: int = 2048):
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.default_max_tokens = default_max_tokens
        self.base_url = (base_url or {
            "openai": "https://api.openai.com/v1",
            "kimi": "https://api.moonshot.ai/v1",
            "kimchi": "https://llm.kimchi.dev/openai/v1",
            "ollama": "http://localhost:11434/v1",
        }.get(provider, "")).rstrip("/")
        if not self.base_url:
            raise LLMError(f"No base_url configured for LLM provider '{provider}'")

    def complete(self, system: str, user: str,
                 max_tokens: int | None = None) -> str:
        max_tokens = max_tokens or self.default_max_tokens
        headers = {}
        key = cs.get_secret(cs.LLM_API_KEY)
        if key:
            headers["Authorization"] = f"Bearer {key}"
        elif self.provider not in ("ollama",):
            raise LLMError("LLM API key not configured — add it in Settings → LLM")
        try:
            resp = httpx.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json={"model": self.model, "max_tokens": max_tokens,
                      "temperature": self.temperature,
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": user}]},
                timeout=180,
            )
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMError(f"LLM API call failed: {exc}") from exc
        choice = resp.json()["choices"][0]
        content = (choice["message"].get("content") or "")
        # some thinking models inline their chain-of-thought as <think> blocks
        content = re.sub(r"<think>.*?(?:</think>|\Z)", "", content,
                         flags=re.S).strip()
        if not content:
            # thinking models put chain-of-thought in reasoning_content; if the
            # token budget ran out before the final answer, content is empty.
            # Never surface reasoning as the answer.
            raise LLMError(
                "Model returned no final content "
                f"(finish_reason={choice.get('finish_reason')}). For thinking "
                "models, raise 'Max tokens' in Settings → LLM.")
        return content


def get_llm() -> Optional[LLMProvider]:
    cfg = get_settings().llm
    if cfg.provider in ("none", ""):
        return None
    if cfg.provider == "anthropic":
        return AnthropicProvider(cfg.model, cfg.base_url, cfg.temperature,
                                 cfg.max_tokens)
    if cfg.provider in ("openai", "azure-openai", "kimi", "kimchi", "ollama",
                        "custom"):
        return OpenAICompatibleProvider(cfg.provider, cfg.model, cfg.base_url,
                                        cfg.temperature, cfg.max_tokens)
    raise LLMError(f"Unknown LLM provider '{cfg.provider}'")


def extract_metadata_llm(md_text: str):
    """LLM-assisted metadata extraction (Module 2 fallback). Returns a
    MeetingMetadata or None when no provider is configured."""
    llm = get_llm()
    if llm is None:
        return None
    from services.metadata_extraction import MeetingMetadata
    raw = llm.complete(
        system=("Extract meeting metadata from the document. Reply with ONLY a "
                "JSON object with keys: meeting_date (yyyy-mm-dd or null), "
                "meeting_title, venue, attendees (array), agenda_items (array), "
                "action_items (array)."),
        user=md_text[:24_000],
        max_tokens=1024,
    )
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise LLMError("LLM metadata response contained no JSON")
    data = json.loads(m.group(0))
    return MeetingMetadata(
        meeting_date=data.get("meeting_date"),
        meeting_title=data.get("meeting_title"),
        venue=data.get("venue"),
        attendees=data.get("attendees") or [],
        agenda_items=data.get("agenda_items") or [],
        action_items=data.get("action_items") or [],
        extraction_method="llm",
    )
