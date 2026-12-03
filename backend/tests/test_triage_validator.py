from typing import cast

import pytest

from app.exceptions import ResponseValidationError
from app.models.triage import Topic, TriageResult
from app.validation.triage import TriageValidator


@pytest.fixture
def validator() -> TriageValidator:
    return TriageValidator()


class TestTriageValidator:

    @pytest.mark.parametrize("topic", list(Topic))
    def test_valid_topic(self, validator, topic):
        response = TriageResult(
            topic=cast(Topic, topic),
            draft="Valid draft",
        )

        assert validator.validate(response) is None

    @pytest.mark.parametrize(
        "topic",
        ["delivery", "pricing", "other"],
    )
    def test_valid_string_topic(self, validator, topic):
        response = TriageResult(
            topic=cast(Topic, topic),
            draft="Valid draft",
        )

        assert validator.validate(response) is None

    @pytest.mark.parametrize(
        "draft",
        [
            "a",
            "  Valid draft  ",
            "First line\nSecond line",
            "Ответ клиенту",
        ],
    )
    def test_valid_draft(self, validator, draft):
        response = TriageResult(
            topic=Topic.OTHER,
            draft=draft,
        )

        assert validator.validate(response) is None

    @pytest.mark.parametrize(
        "topic",
        [
            "unknown",
            "",
            " ",
            "DELIVERY",
            " delivery ",
            None,
            123,
            True,
            [],
            {},
        ],
    )
    def test_invalid_topic(self, validator, topic):
        response = TriageResult(
            topic=cast(Topic, topic),
            draft="Valid draft",
        )

        with pytest.raises(ResponseValidationError):
            validator.validate(response)

    @pytest.mark.parametrize(
        "draft",
        [
            "",
            " ",
            "\t\n\r",
            "\u00a0",
            None,
            123,
            True,
            [],
            {},
            b"draft",
        ],
    )
    def test_invalid_draft(self, validator, draft):
        response = TriageResult(
            topic=Topic.OTHER,
            draft=draft,
        )

        with pytest.raises(ResponseValidationError):
            validator.validate(response)

    @pytest.mark.parametrize(
        "response",
        [
            None,
            "response",
            123,
            [],
            {},
            {
                "topic": "other",
                "draft": "Valid draft",
            },
        ],
    )
    def test_invalid_response_type(self, validator, response):
        with pytest.raises(ResponseValidationError):
            validator.validate(cast(TriageResult, cast(object, response)))
