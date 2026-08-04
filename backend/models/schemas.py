from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str


class InvestigationRequest(BaseModel):
    namespace: str | None = None
    cluster_context: str | None = None


class InvestigationPayload(BaseModel):
    pods: dict[str, Any]
    logs: dict[str, Any]
    events: dict[str, Any]
    deployments: dict[str, Any]
    network: dict[str, Any]


class DiagnosisResponse(BaseModel):
    root_cause: str | None = None
    explanation: str | None = None
    fix: str | None = None
    suggested_fix: str | None = None
    kubectl_command: str | None = None
    kubectl_commands: list[str] = Field(default_factory=list)
    prevention: str | None = None
    confidence: int | None = None
    confidence_reasoning: str | None = None


class InvestigationResponse(BaseModel):
    status: str
    investigation: InvestigationPayload | None = None
    diagnosis: DiagnosisResponse | dict[str, Any] | None = None
    message: str | None = None
