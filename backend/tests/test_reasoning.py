import unittest
from unittest.mock import patch

from backend.ai.agent import AIKubernetesAgent
from backend.ai.confidence_engine import ConfidenceEngine
from backend.ai.fix_recommendation import FixRecommendationEngine
from backend.ai.llm_client import OpenRouterClient
from backend.ai import reasoning
from backend.ai.root_cause_analyzer import RootCauseAnalyzer
from backend.api.investigate import investigate
from backend.models.schemas import InvestigationRequest


class LLMClientTests(unittest.TestCase):
    def test_normalize_max_tokens_caps_to_provider_limit(self) -> None:
        client = OpenRouterClient(model="test-model", api_key="test-key")
        self.assertEqual(client._normalize_max_tokens(65536), 40000)
        self.assertEqual(client._normalize_max_tokens(20000), 20000)


class RootCauseAnalyzerTests(unittest.TestCase):
    def test_extracts_root_cause_from_llm_response(self) -> None:
        analyzer = RootCauseAnalyzer()
        result = analyzer.extract(
            {
                "root_cause": "DATABASE_URL missing",
                "explanation": "Application cannot connect to DB.",
            }
        )
        self.assertEqual(result["root_cause"], "DATABASE_URL missing")
        self.assertEqual(result["explanation"], "Application cannot connect to DB.")


class FixRecommendationEngineTests(unittest.TestCase):
    def test_extracts_fix_and_primary_kubectl_command(self) -> None:
        engine = FixRecommendationEngine()
        result = engine.extract(
            {
                "suggested_fix": "Add missing environment variable.",
                "kubectl_commands": ["kubectl edit deployment payment-service"],
            }
        )
        self.assertEqual(result["fix"], "Add missing environment variable.")
        self.assertEqual(result["kubectl_command"], "kubectl edit deployment payment-service")


class ConfidenceEngineTests(unittest.TestCase):
    def test_normalizes_confidence_score(self) -> None:
        engine = ConfidenceEngine()
        result = engine.extract({"confidence": 92, "confidence_reasoning": "Clear log evidence."})
        self.assertEqual(result["confidence"], 92)
        self.assertEqual(result["confidence_reasoning"], "Clear log evidence.")


class AgentTests(unittest.TestCase):
    @patch("backend.ai.agent.OpenRouterClient.complete")
    def test_agent_builds_structured_diagnosis(self, mock_complete) -> None:
        mock_complete.return_value = {
            "root_cause": "DATABASE_URL missing",
            "explanation": "Application cannot connect to DB.",
            "suggested_fix": "Add missing environment variable.",
            "kubectl_commands": ["kubectl edit deployment payment-service"],
            "prevention": "Validate env vars in CI.",
            "confidence": 92,
            "confidence_reasoning": "Logs clearly show missing env var.",
        }

        diagnosis = AIKubernetesAgent().diagnose(
            {
                "pods": {"status": "CrashLoopBackOff"},
                "logs": {"error": "DATABASE_URL missing"},
                "events": {},
                "deployments": {},
                "network": {},
            }
        )

        self.assertEqual(diagnosis["root_cause"], "DATABASE_URL missing")
        self.assertEqual(diagnosis["fix"], "Add missing environment variable.")
        self.assertEqual(diagnosis["kubectl_command"], "kubectl edit deployment payment-service")
        self.assertEqual(diagnosis["confidence"], 92)


class ReasoningTests(unittest.TestCase):
    def test_normalize_max_tokens_caps_to_provider_limit(self) -> None:
        self.assertEqual(reasoning._normalize_max_tokens(65536), 40000)
        self.assertEqual(reasoning._normalize_max_tokens(20000), 20000)

    @patch("backend.ai.agent.OpenRouterClient.complete")
    def test_generate_diagnosis_returns_error_payload_on_failure(self, mock_complete) -> None:
        mock_complete.side_effect = RuntimeError("budget exceeded")

        result = reasoning.generate_diagnosis({})

        self.assertEqual(result["status"], "error")
        self.assertIn("budget exceeded", result["error"])

    @patch("backend.api.investigate.generate_diagnosis")
    @patch("backend.api.investigate.InvestigationService")
    def test_investigate_returns_ai_diagnosis(self, mock_service_class, mock_generate_diagnosis) -> None:
        mock_service = mock_service_class.return_value
        mock_service.run.return_value = {
            "pods": {"status": "CrashLoopBackOff"},
            "logs": {"error": "DATABASE_URL missing"},
            "events": {},
            "deployments": {},
            "network": {},
        }
        mock_generate_diagnosis.return_value = {
            "status": "success",
            "diagnosis": {
                "root_cause": "DATABASE_URL missing",
                "explanation": "Application cannot connect to DB.",
                "fix": "Add missing environment variable.",
                "kubectl_command": "kubectl edit deployment payment-service",
                "confidence": 92,
            },
        }

        response = investigate(InvestigationRequest(namespace=None))

        self.assertEqual(response.status, "success")
        self.assertIsNotNone(response.diagnosis)
        self.assertEqual(response.diagnosis.root_cause, "DATABASE_URL missing")
        self.assertEqual(response.diagnosis.fix, "Add missing environment variable.")
        self.assertEqual(response.diagnosis.confidence, 92)


if __name__ == "__main__":
    unittest.main()
