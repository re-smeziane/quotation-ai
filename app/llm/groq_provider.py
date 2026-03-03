from pydantic_ai.models.groq import GroqModel
from pydantic_ai.providers.groq import GroqProvider as PydanticGroqProvider
from app.llm.base import LLMProvider
from app.config import settings


class GroqProvider(LLMProvider):
    def get_model(self) -> GroqModel:
        return GroqModel(
            model_name=settings.resolved_model,
            provider=PydanticGroqProvider(api_key=settings.groq_api_key),
        )

    def provider_name(self) -> str:
        return "groq"

    def model_name(self) -> str:
        return settings.resolved_model