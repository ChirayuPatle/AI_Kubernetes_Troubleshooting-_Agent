from backend.kubernetes.kubectl_executor import KubectlExecutor


class NetworkInspector:
    """Inspect services and endpoints for networking issues."""

    def __init__(self, executor: KubectlExecutor) -> None:
        self.executor = executor

    def inspect(self, namespace: str | None = None) -> dict:
        service_args = ["get", "svc"]
        endpoint_args = ["get", "endpoints"]

        if namespace:
            service_args.extend(["-n", namespace])
            endpoint_args.extend(["-n", namespace])
        else:
            service_args.append("-A")
            endpoint_args.append("-A")

        service_result = self.executor.run_json(*service_args)
        endpoint_result = self.executor.run_json(*endpoint_args)

        if not service_result.success:
            return {
                "healthy": None,
                "error": service_result.stderr.strip(),
                "issues": [],
                "total_services": 0,
            }

        services = (service_result.data or {}).get("items", [])
        endpoints = (endpoint_result.data or {}).get("items", []) if endpoint_result.success else []

        endpoint_map = self._build_endpoint_map(endpoints)
        issues: list[dict] = []

        for service in services:
            metadata = service.get("metadata", {})
            spec = service.get("spec", {})
            service_name = metadata.get("name", "unknown")
            service_namespace = metadata.get("namespace", "default")
            service_key = f"{service_namespace}/{service_name}"
            selector = spec.get("selector") or {}
            service_type = spec.get("type", "ClusterIP")

            if service_type == "ExternalName":
                continue

            if not selector:
                issues.append(
                    {
                        "type": "missing_selector",
                        "namespace": service_namespace,
                        "service": service_name,
                        "message": "Service has no pod selector defined.",
                    }
                )
                continue

            endpoint_entry = endpoint_map.get(service_key)
            if endpoint_entry is None:
                issues.append(
                    {
                        "type": "missing_endpoints",
                        "namespace": service_namespace,
                        "service": service_name,
                        "message": "No endpoints object found for service.",
                    }
                )
                continue

            if not endpoint_entry["has_addresses"]:
                issues.append(
                    {
                        "type": "missing_endpoints",
                        "namespace": service_namespace,
                        "service": service_name,
                        "selector": selector,
                        "message": "Service exists but has no ready endpoint addresses.",
                    }
                )

        return {
            "healthy": len(issues) == 0,
            "issues": issues,
            "total_services": len(services),
            "endpoints_available": endpoint_result.success,
        }

    def _build_endpoint_map(self, endpoints: list[dict]) -> dict[str, dict]:
        endpoint_map: dict[str, dict] = {}

        for endpoint in endpoints:
            metadata = endpoint.get("metadata", {})
            key = f"{metadata.get('namespace', 'default')}/{metadata.get('name', 'unknown')}"
            subsets = endpoint.get("subsets", [])

            has_addresses = any(
                subset.get("addresses") for subset in subsets if subset.get("addresses")
            )
            endpoint_map[key] = {"has_addresses": has_addresses, "subsets": subsets}

        return endpoint_map
