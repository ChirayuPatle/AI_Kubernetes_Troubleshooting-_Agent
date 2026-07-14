import unittest

from backend.kubernetes.kubectl_executor import KubectlExecutor


class KubectlExecutorTests(unittest.TestCase):
    def test_build_command_includes_context_when_provided(self) -> None:
        executor = KubectlExecutor(kubeconfig_path="/tmp/config", context="dev-cluster")

        command = executor._build_command("get", "pods")

        self.assertEqual(command, ["kubectl", "--kubeconfig", "/tmp/config", "--context", "dev-cluster", "get", "pods"])


if __name__ == "__main__":
    unittest.main()
