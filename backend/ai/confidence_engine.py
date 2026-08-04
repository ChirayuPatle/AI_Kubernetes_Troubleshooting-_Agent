from typing import Any


class ConfidenceEngine:
    """Extract and normalize confidence scoring from LLM output."""

    def extract(self, llm_response: dict[str, Any], investigation: dict[str, Any] | None = None) -> dict[str, Any]:
        confidence = self._normalize_confidence(llm_response.get("confidence"))
        confidence_reasoning = self._clean_text(llm_response.get("confidence_reasoning"))

        if confidence is None and investigation is not None:
            confidence, confidence_reasoning = self._estimate_from_evidence(investigation, confidence_reasoning)

        return {
            "confidence": confidence,
            "confidence_reasoning": confidence_reasoning,
        }

    def _normalize_confidence(self, value: Any) -> int | None:
        if value is None:
            return None
        try:
            return max(0, min(100, int(value)))
        except (TypeError, ValueError):
            return None

    def _estimate_from_evidence(
        self,
        investigation: dict[str, Any],
        existing_reasoning: str | None,
    ) -> tuple[int | None, str | None]:
        pods = investigation.get("pods", {})
        logs = investigation.get("logs", {})
        events = investigation.get("events", {})

        problematic_pods = pods.get("problematic_pods") or []
        log_entries = logs.get("entries") or {}
        findings = events.get("findings") or []

        signals = 0
        reasons: list[str] = []

        if problematic_pods:
            signals += 1
            reasons.append(f"Pod state = {problematic_pods[0].get('status')}")

        if log_entries:
            signals += 1
            reasons.append("Logs contain relevant failure lines")

        if findings:
            signals += 1
            reasons.append(f"Events include {findings[-1].get('reason')}")

        if signals == 0:
            return None, existing_reasoning

        confidence = min(95, 55 + (signals * 15))
        reasoning = existing_reasoning or "High confidence because:\n- " + "\n- ".join(reasons)
        return confidence, reasoning

    def _clean_text(self, value: Any) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None
