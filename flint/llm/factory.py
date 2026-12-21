from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel

from flint.core.config import Settings

PROVIDER_MAP = {
    "google": "google_genai"
}

def create_model(settings: Settings) -> BaseChatModel:

    
    # Get the selected provider
    provider=PROVIDER_MAP.get(
        settings.flint_provider,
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
    
    return init_chat_model(
            model=settings.flint_model,
            model_provider=provider,
            api_key=settings.get_api_key()
        )
