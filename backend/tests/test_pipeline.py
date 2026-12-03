import asyncio
from unittest.mock import Mock

import pytest

from app.exceptions import (
    AppError,
    HandlerTimeoutError,
    UnexpectedPipelineError,
)
from app.handlers.base import Handler
from app.pipeline import Pipeline, PipelineResult
from app.validation.base import Validator


@pytest.fixture
def handler() -> Mock:
    return Mock(spec=Handler)


@pytest.fixture
def validator() -> Mock:
    return Mock(spec=Validator)


@pytest.fixture
def pipeline(handler, validator) -> Pipeline[str, str]:
    return Pipeline(
        handler=handler,
        validator=validator,
        timeout=0.3,
    )


class TestPipelineResult:

    def test_successful_result(self):
        result = PipelineResult(response="response")

        assert result.succeeded
        assert result.response == "response"
        assert result.error is None

    def test_failed_result(self):
        error = AppError("error")

        result = PipelineResult(error=error)

        assert not result.succeeded
        assert result.response is None
        assert result.error is error

    def test_empty_result_is_invalid(self):
        with pytest.raises(ValueError):
            PipelineResult()

    def test_result_with_response_and_error_is_invalid(self):
        with pytest.raises(ValueError):
            PipelineResult(
                response="response",
                error=AppError("error"),
            )


class TestPipeline:

    def test_success(self, pipeline, handler, validator):
        handler.handle.return_value = "response"

        result = asyncio.run(pipeline.process("request"))

        assert result.succeeded
        assert result.response == "response"
        assert result.error is None

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_called_once_with("response")

    def test_handler_error(self, pipeline, handler, validator):
        error = AppError("handler error")
        handler.handle.side_effect = error

        result = asyncio.run(pipeline.process("request"))

        assert not result.succeeded
        assert result.response is None
        assert result.error is error

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_not_called()

    def test_validator_error(self, pipeline, handler, validator):
        error = AppError("validation error")

        handler.handle.return_value = "response"
        validator.validate.side_effect = error

        result = asyncio.run(pipeline.process("request"))

        assert not result.succeeded
        assert result.response is None
        assert result.error is error

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_called_once_with("response")

    def test_unexpected_handler_error(
        self, pipeline, handler, validator
    ):
        handler.handle.side_effect = RuntimeError("unexpected")

        result = asyncio.run(pipeline.process("request"))

        assert not result.succeeded
        assert result.response is None
        assert isinstance(result.error, UnexpectedPipelineError)

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_not_called()

    def test_unexpected_validator_error(
        self, pipeline, handler, validator
    ):
        handler.handle.return_value = "response"
        validator.validate.side_effect = RuntimeError("unexpected")

        result = asyncio.run(pipeline.process("request"))

        assert not result.succeeded
        assert result.response is None
        assert isinstance(result.error, UnexpectedPipelineError)

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_called_once_with("response")

    def test_timeout_cancels_handler(self, handler, validator):
        cancelled = False

        async def slow_handler(_request):
            nonlocal cancelled

            try:
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                cancelled = True
                raise

        handler.handle.side_effect = slow_handler

        pipeline = Pipeline(
            handler=handler,
            validator=validator,
            timeout=0.01,
        )

        result = asyncio.run(pipeline.process("request"))

        assert not result.succeeded
        assert result.response is None
        assert isinstance(result.error, HandlerTimeoutError)
        assert cancelled

        handler.handle.assert_awaited_once_with("request")
        validator.validate.assert_not_called()