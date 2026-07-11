from fastapi import APIRouter, HTTPException
from loguru import logger

from backend.models.schemas import InvestigationPayload, InvestigationRequest, InvestigationResponse
from backend.services.investigation import InvestigationService

router = APIRouter(tags=["investigation"])


@router.post("/investigate", response_model=InvestigationResponse)
def investigate(request: InvestigationRequest | None = None) -> InvestigationResponse:
    request = request or InvestigationRequest()

    try:
        service = InvestigationService()
        investigation_data = service.run(namespace=request.namespace)
        investigation = InvestigationPayload(**investigation_data)
        return InvestigationResponse(status="success", investigation=investigation)
    except Exception as exc:
        logger.exception("Investigation failed: {}", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc
