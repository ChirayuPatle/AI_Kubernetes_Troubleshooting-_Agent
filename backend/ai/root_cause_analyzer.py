from typing import Any


class RootCauseAnalyzer:
    """Extract and validate correlated root-cause reasoning from LLM output."""

    def extract(self, llm_response: dict[str, Any]) -> dict[str, str | None]:
        root_cause = self._clean_text(llm_response.get("root_cause"))
        explanation = self._clean_text(llm_response.get("explanation"))

        return {
            "root_cause": root_cause,
            "explanation": explanation,
        }

    def correlate(self, investigation: dict[str, Any], llm_response: dict[str, Any]) -> dict[str, str | None]:
        extracted = self.extract(llm_response)

        if extracted["root_cause"] or extracted["explanation"]:
            return extracted

        return self._fallback_from_evidence(investigation)

    def _fallback_from_evidence(self, investigation: dict[str, Any]) -> dict[str, str | None]:
        pods = investigation.get("pods", {})
        logs = investigation.get("logs", {})
        events = investigation.get("events", {})

        problematic_pods = pods.get("problematic_pods") or []
        log_entries = logs.get("entries") or {}

        if problematic_pods and log_entries:
            pod = problematic_pods[0]
            pod_key = f"{pod.get('namespace', 'default')}/{pod.get('name', 'unknown')}"
            log_data = log_entries.get(pod_key, {})
            summary_lines = log_data.get("summary_lines") or []
            log_hint = summary_lines[-1] if summary_lines else log_data.get("error")

            if log_hint:
                return {
                    "root_cause": f"Pod {pod.get('name')} is unhealthy due to startup/runtime failure.",
                    "explanation": (
                        f"Pod status is {pod.get('status')} and logs/events indicate: {log_hint}"
                    ),
                }

        findings = events.get("findings") or []
        if problematic_pods and findings:
            pod = problematic_pods[0]
            event = findings[-1]
            return {
                "root_cause": f"Pod {pod.get('name')} is failing with {pod.get('status')}.",
                "explanation": (
                    f"Event '{event.get('reason')}' on {event.get('object_kind')} "
                    f"{event.get('object_name')}: {event.get('message')}"
                ),
            }

        if problematic_pods:
            pod = problematic_pods[0]
            return {
                "root_cause": f"Pod {pod.get('name')} is unhealthy.",
                "explanation": f"Detected pod status: {pod.get('status')}.",
            }

        return {"root_cause": None, "explanation": None}

    def _clean_text(self, value: Any) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None
