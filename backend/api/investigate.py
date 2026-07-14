from fastapi import APIRouter, HTTPException
from loguru import logger

from backend.ai.reasoning import generate_diagnosis
from backend.models.schemas import InvestigationPayload, InvestigationRequest, InvestigationResponse
from backend.services.investigation import InvestigationService

router = APIRouter(tags=["investigation"])


def _normalize_diagnosis(raw_diagnosis: dict | None) -> dict | None:
    if not isinstance(raw_diagnosis, dict):
        return None

    normalized = dict(raw_diagnosis)
    if "kubectl_command" not in normalized and "kubectl_commands" in normalized:
        commands = normalized.get("kubectl_commands")
        if isinstance(commands, list) and commands:
            normalized["kubectl_command"] = commands[0]
        else:
            normalized["kubectl_command"] = None

    if "fix" not in normalized and "suggested_fix" in normalized:
        normalized["fix"] = normalized.get("suggested_fix")

    return normalized


@router.post("/investigate", response_model=InvestigationResponse)
def investigate(request: InvestigationRequest | None = None) -> InvestigationResponse:
    request = request or InvestigationRequest()

    try:
        service = InvestigationService(context=request.cluster_context)
        investigation_data = service.run(namespace=request.namespace)
        investigation = InvestigationPayload(**investigation_data)

        diagnosis_result = generate_diagnosis(investigation_data)
        diagnosis = None
        message = None
        if diagnosis_result.get("status") == "success":
            diagnosis = _normalize_diagnosis(diagnosis_result.get("diagnosis"))
        else:
            message = diagnosis_result.get("error", "AI diagnosis unavailable")

        if not diagnosis and not message:
            message = "Unable to produce a diagnosis for this cluster context."

        return InvestigationResponse(
            status="success",
            investigation=investigation,
            diagnosis=diagnosis,
            message=message,
        )
    except Exception as exc:
        logger.exception("Investigation failed: {}", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
