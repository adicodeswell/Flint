from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


Provider = Literal[
    "openai",
    "anthropic",
    "google",
    "groq",
    "ollama",
]


class Settings(BaseSettings):

    # Provider and model
    model: str
    # API credentials
    api_key: SecretStr | None = None

    # Ollama configuration
    ollama_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    extra="ignore",
    )

    # Pydantic settings configuration

    def get_api_key(self) -> str | None:
        pass