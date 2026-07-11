from backend.kubernetes.kubectl_executor import KubectlExecutor

PROBLEMATIC_EVENT_REASONS = {
    "FailedScheduling",
    "BackOff",
    "FailedMount",
    "FailedPull",
    "ErrImagePull",
    "Unhealthy",
}

MAX_FINDINGS = 50


class EventsAnalyzer:
    """Analyze Kubernetes events for troubleshooting signals."""

    def __init__(self, executor: KubectlExecutor) -> None:
        self.executor = executor

    def analyze(self, namespace: str | None = None) -> dict:
        args = ["get", "events", "--sort-by=.lastTimestamp"]
        if namespace:
            args.extend(["-n", namespace])
        else:
            args.append("-A")

        result = self.executor.run_json(*args)

        if not result.success:
            return {
                "healthy": None,
                "error": result.stderr.strip(),
                "summary": "Unable to read cluster events.",
                "findings": [],
            }

        items = (result.data or {}).get("items", [])
        findings: list[dict] = []

        for event in items:
            reason = event.get("reason", "")
            event_type = event.get("type", "")
            is_notable = reason in PROBLEMATIC_EVENT_REASONS or event_type == "Warning"

            if not is_notable:
                continue

            involved_object = event.get("involvedObject", {})
            metadata = event.get("metadata", {})

            findings.append(
                {
                    "reason": reason,
                    "type": event_type,
                    "message": event.get("message", ""),
                    "namespace": metadata.get("namespace", involved_object.get("namespace", "")),
                    "object_kind": involved_object.get("kind", ""),
                    "object_name": involved_object.get("name", ""),
                    "count": event.get("count", 1),
                    "last_timestamp": event.get("lastTimestamp")
                    or metadata.get("creationTimestamp"),
                }
            )

        return {
            "healthy": len(findings) == 0,
            "summary": f"Found {len(findings)} notable event(s).",
            "findings": findings[-MAX_FINDINGS:],
            "total_events_scanned": len(items),
        }
