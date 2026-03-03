from pydantic_ai.models.openai import OpenAIModel
from pydantic_ai.providers.openai import OpenAIProvider as PydanticOpenAIProvider
from app.llm.base import LLMProvider
from app.config import settings


class OpenAIProvider(LLMProvider):
    def get_model(self) -> OpenAIModel:
        return OpenAIModel(
            model_name=settings.resolved_model,
            provider=PydanticOpenAIProvider(api_key=settings.openai_api_key),
        )

    def provider_name(self) -> str:
        return "openai"

    def model_name(self) -> str:
        return settings.resolved_model