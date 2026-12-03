from app.models.triage import Topic, TriageResult
from app.validation.base import Validator
from app.exceptions import ResponseValidationError


class TriageValidator(Validator[TriageResult]):
    def validate(self, response: TriageResult) -> None:
        if not isinstance(response, TriageResult):
            raise ResponseValidationError("Model result must be a TriageResult")
        if not isinstance(response.topic, str) or response.topic not in (Topic.DELIVERY, Topic.PRICING, Topic.OTHER):
            raise ResponseValidationError("Model result contains an invalid topic")
        if not isinstance(response.draft, str) or not response.draft.strip():
            raise ResponseValidationError("Model result contains an empty draft")
