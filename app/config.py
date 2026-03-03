from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_env: Literal["development", "production"] = "development"
    log_level: str = "INFO"
    version: str = "1.0.0"

    llm_provider: Literal["groq", "openai", "anthropic", "gemini"] = "groq"
    llm_model: str = ""

    groq_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    gemini_api_key: str = ""

    api_keys: str = "change-me"
    webhook_secret: str = "change-me-webhook-secret"
    max_file_size_mb: int = 10
    max_text_chars: int = 8000

    @property
    def api_keys_list(self) -> list[str]:
        return [k.strip() for k in self.api_keys.split(",") if k.strip()]

    @property
    def resolved_model(self) -> str:
        if self.llm_model:
            return self.llm_model
        return {
            "groq":      "meta-llama/llama-4-scout-17b-16e-instruct",
            "openai":    "gpt-4o-mini",
            "anthropic": "claude-sonnet-4-5",
            "gemini":    "gemini-2.0-flash",
        }[self.llm_provider]


settings = Settings()