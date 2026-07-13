import unittest
from unittest.mock import patch

from backend.ai import reasoning
from backend.api.investigate import investigate
from backend.models.schemas import InvestigationRequest


class ReasoningTests(unittest.TestCase):
    def test_normalize_max_tokens_caps_to_provider_limit(self) -> None:
        self.assertEqual(reasoning._normalize_max_tokens(65536), 40000)
        self.assertEqual(reasoning._normalize_max_tokens(20000), 20000)

    @patch("backend.ai.reasoning._call_openrouter")
    def test_generate_diagnosis_returns_error_payload_on_failure(self, mock_call) -> None:
        mock_call.side_effect = RuntimeError("budget exceeded")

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
                "suggested_fix": "Add missing environment variable.",
                "kubectl_commands": ["kubectl edit deployment payment-service"],
                "confidence": 92,
            },
        }

        response = investigate(InvestigationRequest(namespace=None))

        self.assertEqual(response.status, "success")
        self.assertIsNotNone(response.diagnosis)
        self.assertEqual(response.diagnosis["root_cause"], "DATABASE_URL missing")
        self.assertEqual(response.diagnosis["confidence"], 92)


if __name__ == "__main__":
    unittest.main()
