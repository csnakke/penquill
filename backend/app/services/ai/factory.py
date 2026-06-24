from app.config import Settings
from app.services.ai.base import AIProvider


def get_ai_provider(settings: Settings) -> AIProvider:
    """Return the configured AI provider instance."""
    provider = settings.ai_provider.lower()

    if provider == "claude":
        from app.services.ai.claude_provider import ClaudeProvider
        return ClaudeProvider(
            api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
        )
    elif provider == "openai":
        from app.services.ai.openai_provider import OpenAIProvider
        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )
    else:
        raise ValueError(f"Unknown AI provider: {provider!r}. Use 'claude' or 'openai'.")
