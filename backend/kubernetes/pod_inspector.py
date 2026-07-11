from backend.kubernetes.kubectl_executor import KubectlExecutor

PROBLEMATIC_WAITING_REASONS = {
    "CrashLoopBackOff",
    "ImagePullBackOff",
    "ErrImagePull",
    "ContainerCreating",
}

PROBLEMATIC_PHASES = {"Pending", "Failed", "Unknown"}

PROBLEMATIC_TERMINATED_REASONS = {"OOMKilled", "Error"}


class PodInspector:
    """Inspect pod status and detect unhealthy pods."""

    def __init__(self, executor: KubectlExecutor) -> None:
        self.executor = executor

    def inspect(self, namespace: str | None = None) -> dict:
        args = self._build_get_args("pods", namespace)
        result = self.executor.run_json(*args)

        if not result.success:
            return {
                "healthy": None,
                "error": result.stderr.strip(),
                "problematic_pods": [],
                "total_pods": 0,
            }

        items = (result.data or {}).get("items", [])
        problematic_pods: list[dict] = []

        for pod in items:
            metadata = pod.get("metadata", {})
            status = pod.get("status", {})
            phase = status.get("phase", "Unknown")
            issues = self._collect_issues(status, phase)

            if not issues:
                continue

            problematic_pods.append(
                {
                    "name": metadata.get("name", "unknown"),
                    "namespace": metadata.get("namespace", "default"),
                    "status": issues[0],
                    "issues": issues,
                    "phase": phase,
                }
            )

        return {
            "healthy": len(problematic_pods) == 0,
            "problematic_pods": problematic_pods,
            "total_pods": len(items),
        }

    def _build_get_args(self, resource: str, namespace: str | None) -> list[str]:
        args = ["get", resource]
        if namespace:
            args.extend(["-n", namespace])
        else:
            args.append("-A")
        return args

    def _collect_issues(self, status: dict, phase: str) -> list[str]:
        issues: list[str] = []

        if phase in PROBLEMATIC_PHASES:
            issues.append(phase)

        for key in ("containerStatuses", "initContainerStatuses"):
            for container_status in status.get(key, []):
                issues.extend(self._issues_from_container_status(container_status))

        return list(dict.fromkeys(issues))

    def _issues_from_container_status(self, container_status: dict) -> list[str]:
        issues: list[str] = []
        state = container_status.get("state", {})

        waiting = state.get("waiting", {})
        waiting_reason = waiting.get("reason")
        if waiting_reason in PROBLEMATIC_WAITING_REASONS:
            issues.append(waiting_reason)

        terminated = state.get("terminated", {})
        terminated_reason = terminated.get("reason")
        if terminated_reason in PROBLEMATIC_TERMINATED_REASONS:
            issues.append(terminated_reason)

        last_state = container_status.get("lastState", {})
        last_terminated = last_state.get("terminated", {})
        last_reason = last_terminated.get("reason")
        if last_reason in PROBLEMATIC_TERMINATED_REASONS:
            issues.append(last_reason)

        return issues
