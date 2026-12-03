from dataclasses import dataclass
from enum import StrEnum


class Topic(StrEnum):
    DELIVERY = "delivery"
    PRICING = "pricing"
    OTHER = "other"


class TriageStatus(StrEnum):
    READY = "ready"
    INVALID_INPUT = "invalid_input"
    REQUIRES_MANUAL_REVIEW = "manual_review"


@dataclass(frozen=True)
class TriageResult:
    topic: Topic
    draft: str
