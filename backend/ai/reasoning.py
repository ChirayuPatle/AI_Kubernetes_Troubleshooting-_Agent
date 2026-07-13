from __future__ import annotations

import json
import os
from typing import Any

import httpx
from loguru import logger

from backend.ai.prompt_builder import PromptBuilder
from backend.core.config import settings

PROVIDER_MAX_TOKENS = 40000
DEFAULT_MAX_TOKENS = 2000


def _normalize_max_tokens(requested_max_tokens: int | None = None) -> int:
    configured_limit = max(int(getattr(settings, "openrouter_max_tokens", PROVIDER_MAX_TOKENS) or PROVIDER_MAX_TOKENS), 1)
    provider_limit = min(configured_limit, PROVIDER_MAX_TOKENS)
    if requested_max_tokens is None:
        return provider_limit
    return min(max(int(requested_max_tokens), 1), provider_limit)


def _truncate_prompt(prompt: str, *, max_chars: int = 16000) -> str:
    if len(prompt) <= max_chars:
        return prompt
    return prompt[: max_chars - 120] + "\n... [prompt truncated for token budget]"


def _call_openrouter(system_prompt: str, user_prompt: str, *, max_tokens: int | None = None) -> dict[str, Any]:
    api_key = settings.openrouter_api_key or os.getenv("OPENROUTER_API_KEY", "")
    model = settings.openrouter_model or os.getenv("OPENROUTER_MODEL", "qwen/qwen3-coder")
    if not api_key:
        raise RuntimeError("OpenRouter API key is not configured")

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": _truncate_prompt(user_prompt)},
        ],
        "max_tokens": _normalize_max_tokens(max_tokens),
        "temperature": 0,
    }

    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = httpx.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()

            payload_response = response.json()
            content = payload_response["choices"][0]["message"]["content"]
            if isinstance(content, str):
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    return {"raw_response": content}
            return content
        except (httpx.TimeoutException, httpx.HTTPError, ValueError) as exc:
            last_error = exc
            logger.warning("OpenRouter attempt {}/3 failed: {}", attempt + 1, exc)

    if last_error is not None:
        raise RuntimeError(f"OpenRouter request failed after 3 attempts: {last_error}") from last_error
    raise RuntimeError("OpenRouter request failed")


def analyze_cluster_state(investigation: dict[str, Any] | None = None) -> dict[str, Any]:
    return generate_diagnosis(investigation)


def generate_diagnosis(investigation: dict[str, Any] | None = None, *, max_tokens: int | None = None) -> dict[str, Any]:
    try:
        builder = PromptBuilder()
        system_prompt = builder.build_system_prompt()
        user_prompt = builder.build_user_prompt(investigation or {})
        diagnosis = _call_openrouter(system_prompt, user_prompt, max_tokens=max_tokens)
        return {"status": "success", "diagnosis": diagnosis}
    except Exception as exc:
        logger.exception("OpenRouter diagnosis failed: {}", exc)
        return {"status": "error", "error": str(exc)}
