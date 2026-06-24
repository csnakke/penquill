from typing import Protocol, runtime_checkable


@runtime_checkable
class AIProvider(Protocol):
    """Protocol defining the interface for AI providers."""

    async def complete(self, prompt: str) -> str:
        """Send a prompt and return the full text response."""
        ...

    async def stream(self, prompt: str):
        """Stream the response as an async generator of text chunks."""
        ...
