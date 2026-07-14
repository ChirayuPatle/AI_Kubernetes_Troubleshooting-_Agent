import json
import subprocess
from dataclasses import dataclass, field
from typing import Any

from loguru import logger

from backend.core.config import settings


@dataclass
class KubectlResult:
    success: bool
    stdout: str
    stderr: str
    return_code: int
    command: str
    data: dict[str, Any] | list[Any] | None = field(default=None)


class KubectlExecutor:
    """Safely execute kubectl commands via subprocess."""

    DEFAULT_TIMEOUT_SECONDS = 60

    def __init__(self, kubeconfig_path: str | None = None, context: str | None = None) -> None:
        self.kubeconfig_path = kubeconfig_path or settings.kubeconfig_path or None
        self.context = context or None

    def _build_command(self, *args: str) -> list[str]:
        command = ["kubectl"]
        if self.kubeconfig_path:
            command.extend(["--kubeconfig", self.kubeconfig_path])
        if self.context:
            command.extend(["--context", self.context])
        command.extend(args)
        return command

    def run(self, *args: str, timeout: int | None = None) -> KubectlResult:
        command = self._build_command(*args)
        command_str = " ".join(command)
        timeout_seconds = timeout or self.DEFAULT_TIMEOUT_SECONDS

        logger.info("Running kubectl command: {}", command_str)

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
        except FileNotFoundError:
            logger.error("kubectl binary not found in PATH")
            return KubectlResult(
                success=False,
                stdout="",
                stderr=(
                    "kubectl binary not found. "
                    "Ensure kubectl is installed and available in PATH."
                ),
                return_code=-1,
                command=command_str,
            )
        except subprocess.TimeoutExpired:
            logger.error("kubectl command timed out after {}s", timeout_seconds)
            return KubectlResult(
                success=False,
                stdout="",
                stderr=f"kubectl command timed out after {timeout_seconds} seconds",
                return_code=-1,
                command=command_str,
            )

        if result.returncode != 0:
            logger.warning(
                "kubectl failed (exit {}): {}",
                result.returncode,
                result.stderr.strip() or result.stdout.strip(),
            )
        else:
            logger.debug("kubectl command completed successfully")

        return KubectlResult(
            success=result.returncode == 0,
            stdout=result.stdout,
            stderr=result.stderr,
            return_code=result.returncode,
            command=command_str,
        )

    def run_json(self, *args: str, timeout: int | None = None) -> KubectlResult:
        result = self.run(*args, "-o", "json", timeout=timeout)
        if not result.success or not result.stdout.strip():
            return result

        try:
            result.data = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            logger.error("Failed to parse kubectl JSON output: {}", exc)
            result.success = False
            result.stderr = f"Invalid JSON output from kubectl: {exc}"

        return result
