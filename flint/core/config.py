from typing import Literal

from pydantic import Field, SecretStr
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
    flint_provider: Provider
    flint_model: str = Field(min_length=1)

    # API credentials
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None
    groq_api_key: SecretStr | None = None

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"

    # Pydantic settings configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        str_strip_whitespace=True,
    )

    def get_api_key(self) -> str | None:
        if self.flint_provider == "ollama":
            return None
    
        keys = {
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
            "google": self.google_api_key,
            "groq": self.groq_api_key,
        }
    
        secret = keys.get(self.flint_provider)
    
        if secret is None:
            raise ValueError(
                f"Missing API key for {self.flint_provider}"
            )
    
        api_key = secret.get_secret_value().strip()
    
        if not api_key:
            raise ValueError(
                f"Empty API key for {self.flint_provider}"
            )
    
        return api_key