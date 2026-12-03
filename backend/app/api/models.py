from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.models.triage import Topic, TriageStatus

NonEmptyStr = Annotated[
    str,
    StringConstraints(
        strict=True,
        strip_whitespace=True,
        min_length=1,
    ),
]


class TriageInput(BaseModel):
    text: NonEmptyStr


class TriageReadyResponse(BaseModel):
    status: Literal[TriageStatus.READY] = TriageStatus.READY
    topic: Topic
    draft: NonEmptyStr


class TriageManualReviewResponse(BaseModel):
    status: Literal[TriageStatus.REQUIRES_MANUAL_REVIEW] = (
        TriageStatus.REQUIRES_MANUAL_REVIEW
    )
    topic: None = None
    draft: None = None


class TriageInvalidInputResponse(BaseModel):
    status: Literal[TriageStatus.INVALID_INPUT] = (
        TriageStatus.INVALID_INPUT
    )


TriageResponse = Annotated[
    TriageReadyResponse | TriageManualReviewResponse,
    Field(discriminator="status"),
]
