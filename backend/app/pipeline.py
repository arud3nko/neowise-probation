import asyncio
import logging

from dataclasses import dataclass
from typing import Generic, Optional, TypeVar

from app.handlers.base import Handler
from app.validation.base import Validator
from app.exceptions import AppError, HandlerTimeoutError, UnexpectedPipelineError

RequestT = TypeVar("RequestT")
ResponseT = TypeVar("ResponseT")


@dataclass(frozen=True)
class PipelineResult(Generic[ResponseT]):
    response: ResponseT | None = None
    error: AppError | None = None

    def __post_init__(self) -> None:
        if (self.response is None) == (self.error is None):
            raise ValueError(
                "PipelineResult must contain either a response or an error"
            )

    @property
    def succeeded(self) -> bool:
        return self.error is None


class Pipeline(Generic[RequestT, ResponseT]):
    def __init__(
            self,
            handler: Handler[RequestT, ResponseT],
            validator: Validator[ResponseT],
            timeout: float = 0.3,
            logger: Optional[logging.Logger] = None,
    ):
        self._handler = handler
        self._validator = validator
        self._timeout = timeout

        self._logger = logger if logger is not None else logging.getLogger(__name__)

    async def process(
            self,
            request: RequestT,
    ) -> PipelineResult[ResponseT]:
        try:
            response = await asyncio.wait_for(
                self._handler.handle(request),
                timeout=self._timeout,
            )

            self._validator.validate(response)

            return PipelineResult(response=response)

        except TimeoutError:
            self._logger.warning(
                "Handler timed out after %.3f seconds",
                self._timeout,
            )

            return PipelineResult(
                error=HandlerTimeoutError(
                    "Model response timed out"
                ),
            )

        except AppError as exc:
            self._logger.warning(
                "Pipeline failed: %s",
                type(exc).__name__,
            )

            return PipelineResult(error=exc)

        except Exception as e:
            self._logger.exception(
                "Unexpected pipeline execution error",
                exc_info=e,
            )

            return PipelineResult(
                error=UnexpectedPipelineError(
                    "Unexpected pipeline error"
                ),
            )
