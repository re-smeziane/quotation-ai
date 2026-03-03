from pydantic_ai.models.gemini import GeminiModel
from pydantic_ai.providers.google_gla import GoogleGLAProvider
from app.llm.base import LLMProvider
from app.config import settings


class GeminiProvider(LLMProvider):
    def get_model(self) -> GeminiModel:
        return GeminiModel(
            model_name=settings.resolved_model,
            provider=GoogleGLAProvider(api_key=settings.gemini_api_key),
        )

    def provider_name(self) -> str:
        return "gemini"

    def model_name(self) -> str:
        return settings.resolved_model