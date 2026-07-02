"""
Provider-agnostic LLM client.

Every agent calls `get_llm_client().generate(...)` and never touches a
vendor SDK directly. Swapping LLM_PROVIDER in config.py (or .env) is
the only change needed to move from Claude to OpenAI or Gemini -
no agent code changes.
"""
import json
from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Any, Optional

from loguru import logger
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class LLMClient(ABC):
    """Common interface every provider implementation must satisfy."""

    @abstractmethod
    def generate(self, system: str, prompt: str, max_tokens: int = 2000) -> str:
        """Return raw text completion for a single-turn prompt."""
        raise NotImplementedError

    def generate_json(self, system: str, prompt: str, max_tokens: int = 2000) -> Any:
        """
        Convenience wrapper: instructs the model to return ONLY JSON,
        strips markdown fences defensively, and parses it.
        Raises ValueError if the model did not return valid JSON.
        """
        json_system = (
            system
            + "\n\nCRITICAL: Respond with ONLY valid JSON. No preamble, "
            "no markdown code fences, no explanation before or after."
        )
        raw = self.generate(json_system, prompt, max_tokens=max_tokens)
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
        cleaned = cleaned.strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            logger.error(f"LLM did not return valid JSON: {raw[:500]}")
            raise ValueError(f"LLM response was not valid JSON: {exc}") from exc


class AnthropicClient(LLMClient):
    def __init__(self, api_key: str, model: str):
        from anthropic import Anthropic  # local import keeps startup fast if unused

        self._client = Anthropic(api_key=api_key)
        self._model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(self, system: str, prompt: str, max_tokens: int = 2000) -> str:
        response = self._client.messages.create(
            model=self._model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if block.type == "text")


class OpenAIClient(LLMClient):
    """Stub adapter - implement when OPENAI_API_KEY is provided."""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        from openai import OpenAI  # noqa: local import, optional dependency

        self._client = OpenAI(api_key=api_key)
        self._model = model

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(self, system: str, prompt: str, max_tokens: int = 2000) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content or ""


class GeminiClient(LLMClient):
    """Stub adapter - implement when GEMINI_API_KEY is provided."""

    def __init__(self, api_key: str, model: str = "gemini-1.5-pro"):
        import google.generativeai as genai  # noqa: optional dependency

        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(model)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(self, system: str, prompt: str, max_tokens: int = 2000) -> str:
        result = self._model.generate_content(f"{system}\n\n{prompt}")
        return result.text


@lru_cache
def get_llm_client() -> LLMClient:
    """Factory that returns the configured provider's client, cached per-process."""
    provider = settings.LLM_PROVIDER.lower()
    if provider == "anthropic":
        return AnthropicClient(settings.ANTHROPIC_API_KEY, settings.ANTHROPIC_MODEL)
    if provider == "openai":
        return OpenAIClient(settings.OPENAI_API_KEY)
    if provider == "gemini":
        return GeminiClient(settings.GEMINI_API_KEY)
    raise ValueError(f"Unknown LLM_PROVIDER: {provider}")
