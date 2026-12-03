import asyncio
import json
from typing import Any, cast

from app.models.triage import Topic, TriageResult
from app.handlers.base import Handler
from app.exceptions import HandlerResponseError, ProviderError


class _MockAIHandler:
    async def classify(self, text: str) -> str:
        lower = text.lower()
        if "[timeout]" in lower:
            await asyncio.sleep(1.2)
        if "[error]" in lower:
            raise RuntimeError("Mock provider unavailable")
        if "[bad-json]" in lower:
            return "model output is not JSON"

        topic = "other"
        if "достав" in lower:
            topic = "delivery"
        if "цен" in lower or "стоим" in lower:
            topic = "pricing"
        if "[bad-topic]" in lower:
            topic = "refund"

        return json.dumps(
            {
                "topic": topic,
                "draft": "  " if "[empty-draft]" in lower else "Спасибо за обращение. Уточним детали заявки.",
            },
            ensure_ascii=False,
        )


class MockAIHandler(_MockAIHandler, Handler[str, TriageResult]):
    async def handle(self, request: str) -> TriageResult:
        try:
            raw_result = await self.classify(request)
        except asyncio.CancelledError:
            raise
        except Exception as error:
            raise ProviderError(str(error)) from error

        try:
            result: Any = json.loads(raw_result)
            if not isinstance(result, dict):
                raise TypeError("Model response must be an object")
            return TriageResult(
                topic=cast(Topic, result["topic"]),
                draft=result["draft"],
            )
        except (json.JSONDecodeError, TypeError, KeyError) as error:
            raise HandlerResponseError("Model returned an invalid JSON response") from error
