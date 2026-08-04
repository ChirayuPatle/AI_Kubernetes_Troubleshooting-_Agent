from typing import Any


class FixRecommendationEngine:
    """Extract actionable Kubernetes fix recommendations from LLM output."""

    def extract(self, llm_response: dict[str, Any]) -> dict[str, Any]:
        fix = self._clean_text(llm_response.get("fix")) or self._clean_text(
            llm_response.get("suggested_fix")
        )
        commands = llm_response.get("kubectl_commands")
        kubectl_commands = commands if isinstance(commands, list) else []
        kubectl_command = self._clean_text(llm_response.get("kubectl_command"))

        if not kubectl_command and kubectl_commands:
            kubectl_command = self._clean_text(kubectl_commands[0])

        prevention = self._clean_text(llm_response.get("prevention"))

        return {
            "fix": fix,
            "suggested_fix": fix,
            "kubectl_command": kubectl_command,
            "kubectl_commands": [cmd for cmd in kubectl_commands if isinstance(cmd, str) and cmd.strip()],
            "prevention": prevention,
        }

    def _clean_text(self, value: Any) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None
