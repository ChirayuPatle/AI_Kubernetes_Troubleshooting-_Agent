from loguru import logger

from backend.kubernetes.deployment_inspector import DeploymentInspector
from backend.kubernetes.events_analyzer import EventsAnalyzer
from backend.kubernetes.kubectl_executor import KubectlExecutor
from backend.kubernetes.logs_collector import LogsCollector
from backend.kubernetes.network_inspector import NetworkInspector
from backend.kubernetes.pod_inspector import PodInspector


class InvestigationService:
    """Orchestrate Kubernetes evidence collection like a junior DevOps engineer."""

    def __init__(self, executor: KubectlExecutor | None = None, *, context: str | None = None) -> None:
        self.executor = executor or KubectlExecutor(context=context)
        self.context = context
        self.pod_inspector = PodInspector(self.executor)
        self.logs_collector = LogsCollector(self.executor)
        self.events_analyzer = EventsAnalyzer(self.executor)
        self.deployment_inspector = DeploymentInspector(self.executor)
        self.network_inspector = NetworkInspector(self.executor)

    def run(self, namespace: str | None = None) -> dict:
        logger.info("Starting Kubernetes investigation (namespace={})", namespace or "all")

        pods = self.pod_inspector.inspect(namespace)
        logs = self.logs_collector.collect(
            pods.get("problematic_pods", []),
            namespace,
        )
        events = self.events_analyzer.analyze(namespace)
        deployments = self.deployment_inspector.inspect(namespace)
        network = self.network_inspector.inspect(namespace)

        investigation = {
            "pods": pods,
            "logs": logs,
            "events": events,
            "deployments": deployments,
            "network": network,
        }

        logger.info("Kubernetes investigation completed")
        return investigation


def run_investigation(namespace: str | None = None, *, context: str | None = None) -> dict:
    return InvestigationService(context=context).run(namespace=namespace)
