from collections.abc import AsyncIterator, Sequence
from typing import Any

from openai import APIConnectionError, APITimeoutError, AsyncOpenAI, OpenAIError

from app.core.config import settings
from app.core.utils import compact_error, model_label
from app.schemas import ChatMessage, ConnectionStatus, SamplingParams


class LLMClient:
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self._model = model or settings.model_name
        self._client = AsyncOpenAI(
            base_url=base_url or settings.llm_base_url_text,
            api_key=api_key or settings.llm_api_key,
            timeout=timeout or settings.llm_request_timeout_seconds,
        )

    @property
    def model(self) -> str:
        return self._model

    async def status(self) -> ConnectionStatus:
        try:
            models = await self._client.models.list()
        except (APIConnectionError, APITimeoutError, OpenAIError) as error:
            return ConnectionStatus(
                connected=False,
                message=f"LLM service unavailable: {compact_error(str(error))}",
            )

        available_models = [item.id for item in models.data]
        resolved_model = available_models[0] if available_models else self._model
        return ConnectionStatus(
            connected=True,
            message=f"Connected to {model_label(resolved_model)}",
            model=resolved_model,
        )

    async def chat_completion_stream(
        self,
        messages: Sequence[ChatMessage],
        sampling: SamplingParams,
    ) -> AsyncIterator[str]:
        stream = await self._client.chat.completions.create(
            **self.build_chat_payload(messages, sampling)
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    def build_chat_payload(
        self,
        messages: Sequence[ChatMessage],
        sampling: SamplingParams,
    ) -> dict[str, Any]:
        return {
            "model": self._model,
            "messages": [message.to_openai() for message in messages],
            "temperature": sampling.temperature,
            "top_p": sampling.top_p,
            "stream": True,
            "extra_body": {"min_p": sampling.min_p},
        }
