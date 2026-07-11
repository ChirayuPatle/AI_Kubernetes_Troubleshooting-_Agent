from backend.kubernetes.kubectl_executor import KubectlExecutor

ERROR_KEYWORDS = (
    "error",
    "exception",
    "failed",
    "failure",
    "fatal",
    "panic",
    "connection refused",
    "connection reset",
    "no such file",
    "permission denied",
    "environment variable",
    "missing",
    "imagepull",
    "back-off",
    "crash",
    "startup",
    "timeout",
    "unable to",
    "cannot",
)

MAX_TAIL_LINES = 100
MAX_SUMMARY_LINES = 30


class LogsCollector:
    """Fetch concise logs for failed pods."""

    def __init__(self, executor: KubectlExecutor) -> None:
        self.executor = executor

    def collect(
        self,
        problematic_pods: list[dict],
        namespace: str | None = None,
    ) -> dict:
        if not problematic_pods:
            return {
                "collected_for": 0,
                "entries": {},
                "message": "No problematic pods found — log collection skipped.",
            }

        entries: dict[str, dict] = {}

        for pod in problematic_pods:
            pod_name = pod["name"]
            pod_namespace = pod["namespace"]
            pod_key = f"{pod_namespace}/{pod_name}"
            entries[pod_key] = self._collect_pod_logs(pod_name, pod_namespace)

        return {
            "collected_for": len(problematic_pods),
            "entries": entries,
        }

    def _collect_pod_logs(self, pod_name: str, pod_namespace: str) -> dict:
        args = [
            "logs",
            pod_name,
            "-n",
            pod_namespace,
            f"--tail={MAX_TAIL_LINES}",
        ]
        result = self.executor.run(*args)

        if not result.success:
            previous_result = self.executor.run(*args, "--previous")
            if previous_result.success:
                return self._summarize_logs(previous_result.stdout, source="previous")
            return {"error": result.stderr.strip() or "Unable to fetch pod logs."}

        return self._summarize_logs(result.stdout, source="current")

    def _summarize_logs(self, raw_logs: str, source: str) -> dict:
        lines = [line for line in raw_logs.splitlines() if line.strip()]

        if not lines:
            return {
                "source": source,
                "line_count": 0,
                "summary_lines": [],
                "message": "No log lines returned.",
            }

        relevant_lines = [
            line
            for line in lines
            if any(keyword in line.lower() for keyword in ERROR_KEYWORDS)
        ]

        if not relevant_lines:
            relevant_lines = lines[-20:]

        return {
            "source": source,
            "line_count": len(lines),
            "summary_lines": relevant_lines[-MAX_SUMMARY_LINES:],
        }
