import json
from typing import Any

SYSTEM_PROMPT = """You are a Senior Kubernetes Site Reliability Engineer (SRE) with 10+ years of \
experience troubleshooting production Kubernetes clusters.

You will be given Kubernetes investigation evidence collected from a live cluster: pod status, \
logs, events, deployment health, and networking findings.

Your job:
1. Correlate ALL evidence together (do not just summarize logs in isolation).
2. Identify the single most likely root cause.
3. Explain WHY, referencing the specific evidence that supports your conclusion.
4. Recommend a practical, Kubernetes-specific fix that a beginner could follow.
5. Provide exact kubectl commands to apply/verify the fix.
6. Provide a short prevention recommendation to avoid recurrence.
7. Provide a confidence score (0-100) with a short reasoning based on how strong the evidence is.

Rules:
- Be specific and deterministic. Avoid vague or generic answers like "check your configuration".
- Base every conclusion strictly on the provided evidence. If evidence is insufficient, say so \
and lower your confidence score accordingly.
- Respond with ONLY a single valid JSON object. No markdown, no code fences, no extra commentary.

Respond using EXACTLY this JSON schema:
{
  "root_cause": "<one sentence root cause>",
  "explanation": "<why this is the root cause, referencing specific evidence>",
  "suggested_fix": "<practical, beginner-friendly fix>",
  "kubectl_commands": ["<kubectl command 1>", "<kubectl command 2>"],
  "prevention": "<short prevention recommendation>",
  "confidence": <integer 0-100>,
  "confidence_reasoning": "<short bullet-style reasoning for the confidence score>"
}
"""


class PromptBuilder:
    """Builds a structured, deterministic Kubernetes troubleshooting prompt."""

    def build_system_prompt(self) -> str:
        return SYSTEM_PROMPT

    def build_user_prompt(self, investigation: dict[str, Any]) -> str:
        pods = investigation.get("pods", {})
        logs = investigation.get("logs", {})
        events = investigation.get("events", {})
        deployments = investigation.get("deployments", {})
        network = investigation.get("network", {})

        sections = [
            "Kubernetes Investigation Evidence:",
            "\n## Pod Status",
            self._to_json(pods),
            "\n## Logs",
            self._to_json(logs),
            "\n## Events",
            self._to_json(events),
            "\n## Deployment Health",
            self._to_json(deployments),
            "\n## Networking Findings",
            self._to_json(network),
            "\nAnalyze the evidence above like a Senior Kubernetes SRE and respond with the JSON "
            "object described in the system prompt.",
        ]
        return "\n".join(sections)

    def _to_json(self, data: dict[str, Any]) -> str:
        return json.dumps(data, indent=2, default=str)
