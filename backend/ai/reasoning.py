from __future__ import annotations

from typing import Any

from loguru import logger

from backend.ai.agent import AIKubernetesAgent
from backend.ai.llm_client import OpenRouterClient, PROVIDER_MAX_TOKENS


def _normalize_max_tokens(requested_max_tokens: int | None = None) -> int:
    client = OpenRouterClient()
    return client._normalize_max_tokens(requested_max_tokens)


def analyze_cluster_state(investigation: dict[str, Any] | None = None) -> dict[str, Any]:
    return generate_diagnosis(investigation)


def generate_diagnosis(
    investigation: dict[str, Any] | None = None,
    *,
    max_tokens: int | None = None,
) -> dict[str, Any]:
    try:
        agent = AIKubernetesAgent()
        diagnosis = agent.diagnose(investigation or {}, max_tokens=max_tokens)
        return {"status": "success", "diagnosis": diagnosis}
    except Exception as exc:
        logger.exception("OpenRouter diagnosis failed: {}", exc)
        return {"status": "error", "error": str(exc)}


__all__ = [
    "PROVIDER_MAX_TOKENS",
    "AIKubernetesAgent",
    "analyze_cluster_state",
    "generate_diagnosis",
    "_normalize_max_tokens",
]
