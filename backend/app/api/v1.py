from fastapi import APIRouter, status

from app.api.deps import TriagePipelineDep
from app.api.models import (
    TriageInput,
    TriageResponse,
    TriageReadyResponse,
    TriageManualReviewResponse,
    TriageInvalidInputResponse,
)

router = APIRouter()


@router.post(
    "/triage",
    response_model=TriageResponse,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": TriageInvalidInputResponse,
        },
    },
)
async def triage(
        payload: TriageInput,
        pipeline: TriagePipelineDep,
) -> TriageResponse:
    result = await pipeline.process(payload.text)

    if not result.succeeded or result.response is None:
        return TriageManualReviewResponse()

    return TriageReadyResponse(
        topic=result.response.topic,
        draft=result.response.draft,
    )
