from typing import AsyncGenerator

import anthropic

from app.services.ai.base import AIProvider


class ClaudeProvider:
    """AI provider implementation using the Anthropic Claude API."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-5"):
        self._client = anthropic.AsyncAnthropic(api_key=api_key)
        self._model = model

    async def complete(self, prompt: str) -> str:
        """Send a prompt and return the complete text response."""
        message = await self._client.messages.create(
            model=self._model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )
        # Extract text from the first content block
        for block in message.content:
            if hasattr(block, "text"):
                return block.text
        return ""

    async def stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Stream the response as an async generator of text chunks."""
        async with self._client.messages.stream(
            model=self._model,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            async for text in stream.text_stream:
                yield text
