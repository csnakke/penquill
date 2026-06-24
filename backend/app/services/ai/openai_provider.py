from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.services.ai.base import AIProvider


class OpenAIProvider:
    """AI provider implementation using the OpenAI API."""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    async def complete(self, prompt: str) -> str:
        """Send a prompt and return the complete text response."""
        response = await self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2048,
        )
        choice = response.choices[0]
        return choice.message.content or ""

    async def stream(self, prompt: str) -> AsyncGenerator[str, None]:
        """Stream the response as an async generator of text chunks."""
        stream = await self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2048,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
