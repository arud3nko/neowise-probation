from abc import ABC, abstractmethod
from typing import Generic, TypeVar

RequestT = TypeVar("RequestT")
ResponseT = TypeVar("ResponseT")


class Handler(ABC, Generic[RequestT, ResponseT]):
    @abstractmethod
    async def handle(self, request: RequestT) -> ResponseT:
        pass
