from typing import Annotated

from fastapi import Depends

from app.models.triage import TriageResult
from app.handlers.mock_ai_handler import MockAIHandler
from app.pipeline import Pipeline
from app.validation.triage import TriageValidator


def get_triage_pipeline(
) -> Pipeline[str, TriageResult]:
    return Pipeline(
        handler=MockAIHandler(),
        validator=TriageValidator(),
        timeout=0.3,
    )

TriagePipelineDep = Annotated[Pipeline[str, TriageResult], Depends(get_triage_pipeline)]
