from abc import ABC, abstractmethod
from pydantic_ai.models import Model


class LLMProvider(ABC):
    """Abstract interface for all LLM providers."""

    @abstractmethod
    def get_model(self) -> Model:
        """Return a Pydantic AI compatible model instance."""
        ...

    @abstractmethod
    def provider_name(self) -> str:
        ...

    @abstractmethod
    def model_name(self) -> str:
        ...
