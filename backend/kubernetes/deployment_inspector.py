from backend.kubernetes.kubectl_executor import KubectlExecutor


class DeploymentInspector:
    """Inspect deployments for replica and rollout issues."""

    def __init__(self, executor: KubectlExecutor) -> None:
        self.executor = executor

    def inspect(self, namespace: str | None = None) -> dict:
        args = ["get", "deployments"]
        if namespace:
            args.extend(["-n", namespace])
        else:
            args.append("-A")

        result = self.executor.run_json(*args)

        if not result.success:
            return {
                "healthy": None,
                "error": result.stderr.strip(),
                "unhealthy_deployments": [],
                "total_deployments": 0,
            }

        items = (result.data or {}).get("items", [])
        unhealthy_deployments: list[dict] = []

        for deployment in items:
            metadata = deployment.get("metadata", {})
            spec = deployment.get("spec", {})
            status = deployment.get("status", {})

            desired_replicas = spec.get("replicas", 1)
            available_replicas = status.get("availableReplicas", 0) or 0
            unavailable_replicas = status.get("unavailableReplicas", 0) or 0
            updated_replicas = status.get("updatedReplicas", 0) or 0
            ready_replicas = status.get("readyReplicas", 0) or 0

            issues = self._collect_issues(
                desired_replicas=desired_replicas,
                available_replicas=available_replicas,
                unavailable_replicas=unavailable_replicas,
                updated_replicas=updated_replicas,
                ready_replicas=ready_replicas,
                conditions=status.get("conditions", []),
            )

            if not issues:
                continue

            unhealthy_deployments.append(
                {
                    "name": metadata.get("name", "unknown"),
                    "namespace": metadata.get("namespace", "default"),
                    "desired_replicas": desired_replicas,
                    "available_replicas": available_replicas,
                    "unavailable_replicas": unavailable_replicas,
                    "ready_replicas": ready_replicas,
                    "updated_replicas": updated_replicas,
                    "issues": issues,
                }
            )

        return {
            "healthy": len(unhealthy_deployments) == 0,
            "unhealthy_deployments": unhealthy_deployments,
            "total_deployments": len(items),
        }

    def _collect_issues(
        self,
        desired_replicas: int,
        available_replicas: int,
        unavailable_replicas: int,
        updated_replicas: int,
        ready_replicas: int,
        conditions: list[dict],
    ) -> list[str]:
        issues: list[str] = []

        if unavailable_replicas > 0:
            issues.append(f"{unavailable_replicas} unavailable replica(s)")

        if available_replicas < desired_replicas:
            issues.append(
                f"available replicas ({available_replicas}) "
                f"below desired ({desired_replicas})"
            )

        if ready_replicas < desired_replicas:
            issues.append(
                f"ready replicas ({ready_replicas}) below desired ({desired_replicas})"
            )

        if updated_replicas < desired_replicas:
            issues.append(
                f"updated replicas ({updated_replicas}) below desired ({desired_replicas})"
            )

        for condition in conditions:
            condition_type = condition.get("type", "")
            condition_status = condition.get("status", "")
            reason = condition.get("reason", "")
            message = condition.get("message", "")

            if condition_type == "Available" and condition_status == "False":
                issues.append(f"Not available: {message or reason}")

            if condition_type == "Progressing" and condition_status == "False":
                issues.append(f"Rollout failed: {message or reason}")

        return list(dict.fromkeys(issues))
