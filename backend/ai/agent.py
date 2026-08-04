from typing import Any

from loguru import logger

from backend.ai.confidence_engine import ConfidenceEngine
from backend.ai.fix_recommendation import FixRecommendationEngine
from backend.ai.llm_client import OpenRouterClient
from backend.ai.prompt_builder import PromptBuilder
from backend.ai.root_cause_analyzer import RootCauseAnalyzer


class AIKubernetesAgent:
    """Orchestrate prompt building, LLM reasoning, and structured diagnosis output."""

    def __init__(
        self,
        prompt_builder: PromptBuilder | None = None,
        llm_client: OpenRouterClient | None = None,
        root_cause_analyzer: RootCauseAnalyzer | None = None,
        fix_engine: FixRecommendationEngine | None = None,
        confidence_engine: ConfidenceEngine | None = None,
    ) -> None:
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.llm_client = llm_client or OpenRouterClient()
        self.root_cause_analyzer = root_cause_analyzer or RootCauseAnalyzer()
        self.fix_engine = fix_engine or FixRecommendationEngine()
        self.confidence_engine = confidence_engine or ConfidenceEngine()

    def diagnose(self, investigation: dict[str, Any], *, max_tokens: int | None = None) -> dict[str, Any]:
        logger.info("Starting AI diagnosis for Kubernetes investigation evidence")

        system_prompt = self.prompt_builder.build_system_prompt()
        user_prompt = self.prompt_builder.build_user_prompt(investigation)
        llm_response = self.llm_client.complete(system_prompt, user_prompt, max_tokens=max_tokens)

        diagnosis: dict[str, Any] = {}
        diagnosis.update(self.root_cause_analyzer.correlate(investigation, llm_response))
        diagnosis.update(self.fix_engine.extract(llm_response))
        diagnosis.update(self.confidence_engine.extract(llm_response, investigation))

        logger.info("AI diagnosis completed with confidence={}", diagnosis.get("confidence"))
        return diagnosis
