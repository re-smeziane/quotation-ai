from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.anthropic import AnthropicProvider as PydanticAnthropicProvider
from app.llm.base import LLMProvider
from app.config import settings


class AnthropicProvider(LLMProvider):
    def get_model(self) -> AnthropicModel:
        return AnthropicModel(
            model_name=settings.resolved_model,
            provider=PydanticAnthropicProvider(api_key=settings.anthropic_api_key),
        )

    def provider_name(self) -> str:
        return "anthropic"

    def model_name(self) -> str:
        return settings.resolved_model