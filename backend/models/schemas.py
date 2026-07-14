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


class InvestigationResponse(BaseModel):
    status: str
    investigation: InvestigationPayload | None = None
    diagnosis: dict[str, Any] | None = None
    message: str | None = None


class DiagnosisResponse(BaseModel):
    root_cause: str | None = None
    suggested_fix: str | None = None
