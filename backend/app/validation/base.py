from abc import ABC, abstractmethod
from typing import Generic, TypeVar

ResponseT = TypeVar("ResponseT")


class Validator(ABC, Generic[ResponseT]):
    @abstractmethod
    def validate(self, response: ResponseT) -> None:
        pass
