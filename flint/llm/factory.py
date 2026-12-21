from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel

from flint.core.config import Settings


def create_model(settings: Settings) -> BaseChatModel:

    # Supported providers
    provider_map = {
    "google": "google_genai",
    "openai": "openai",
    "anthropic": "anthropic",
    "groq": "groq",
    "ollama": "ollama"
    }
    # Get the selected provider
    provider=provider_map.get(
        settings.flint_provider
    )

    # Handle provider naming differences
    
    # Initialize Ollama separately
    if provider == "ollama":
        return init_chat_model(
            model=settings.flint_model,
            model_provider=provider,
            base_url=settings.ollama_base_url,
        )
    # Initialize cloud providers
    else:
        model=init_chat_model(
            model=settings.flint_model,
            model_provider=provider,
            api_key=settings.get_api_key()
        )

    # Return the initialized model
    return model
    pass