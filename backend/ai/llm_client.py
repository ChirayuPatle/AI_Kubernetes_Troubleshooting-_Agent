from __future__ import annotations

import json
import os
from typing import Any

import httpx
from loguru import logger

from backend.core.config import settings

PROVIDER_MAX_TOKENS = 40000
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_TIMEOUT_SECONDS = 60.0
MAX_RETRIES = 3


class OpenRouterClient:
    """Call OpenRouter using the API key provisioned via InsForge."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.api_key = api_key or settings.openrouter_api_key or os.getenv("OPENROUTER_API_KEY", "")
        self.model = model or settings.openrouter_model or os.getenv("OPENROUTER_MODEL", "")
        self.timeout = timeout

    def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("OpenRouter API key is not configured")
        if not self.model:
            raise RuntimeError("OpenRouter model is not configured")

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": self._truncate_prompt(user_prompt)},
            ],
            "max_tokens": self._normalize_max_tokens(max_tokens),
            "temperature": 0,
        }

        last_error: Exception | None = None
        for attempt in range(MAX_RETRIES):
            try:
                response = httpx.post(
                    OPENROUTER_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                    timeout=self.timeout,
                )
                response.raise_for_status()
                return self._parse_response(response.json())
            except (httpx.TimeoutException, httpx.HTTPError, ValueError) as exc:
                last_error = exc
                logger.warning("OpenRouter attempt {}/{} failed: {}", attempt + 1, MAX_RETRIES, exc)

        if last_error is not None:
            raise RuntimeError(f"OpenRouter request failed after {MAX_RETRIES} attempts: {last_error}") from last_error
        raise RuntimeError("OpenRouter request failed")

    def _parse_response(self, payload: dict[str, Any]) -> dict[str, Any]:
        content = payload["choices"][0]["message"]["content"]
        if isinstance(content, str):
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return {"raw_response": content}
        if isinstance(content, dict):
            return content
        return {"raw_response": str(content)}

    def _normalize_max_tokens(self, requested_max_tokens: int | None = None) -> int:
        configured_limit = max(
            int(getattr(settings, "openrouter_max_tokens", PROVIDER_MAX_TOKENS) or PROVIDER_MAX_TOKENS),
            1,
        )
        provider_limit = min(configured_limit, PROVIDER_MAX_TOKENS)
        if requested_max_tokens is None:
            return provider_limit
        return min(max(int(requested_max_tokens), 1), provider_limit)

    def _truncate_prompt(self, prompt: str, *, max_chars: int = 16000) -> str:
        if len(prompt) <= max_chars:
            return prompt
        return prompt[: max_chars - 120] + "\n... [prompt truncated for token budget]"
