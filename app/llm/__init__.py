from app.llm.base import LLMProvider
from app.config import settings


def get_provider() -> LLMProvider:
    match settings.llm_provider:
        case "groq":
            from app.llm.groq_provider import GroqProvider
            return GroqProvider()
        case "openai":
            from app.llm.openai_provider import OpenAIProvider
            return OpenAIProvider()
        case "anthropic":
            from app.llm.anthropic_provider import AnthropicProvider
            return AnthropicProvider()
        case "gemini":
            from app.llm.gemini_provider import GeminiProvider
            return GeminiProvider()
        case _:
            raise ValueError(f"Unknown LLM provider: {settings.llm_provider}")