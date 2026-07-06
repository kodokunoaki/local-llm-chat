from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChatRole(StrEnum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


class ChatMessage(BaseModel):
    role: ChatRole
    content: str = Field(min_length=1)

    def to_openai(self) -> dict[str, str]:
        return {"role": self.role.value, "content": self.content}


class SamplingParams(BaseModel):
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    min_p: float = Field(default=0.05, ge=0.0, le=1.0)

    @field_validator("temperature", mode="before")
    @classmethod
    def clamp_temperature(cls, value: Any) -> float:
        return _clamp_float(value, lower=0.0, upper=2.0)

    @field_validator("top_p", "min_p", mode="before")
    @classmethod
    def clamp_probability(cls, value: Any) -> float:
        return _clamp_float(value, lower=0.0, upper=1.0)


class ConnectionStatus(BaseModel):
    connected: bool
    message: str
    model: str | None = None


class LLMResponseChunk(BaseModel):
    content: str = ""
    finished: bool = False


class ChatRequest(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    messages: list[ChatMessage]
    sampling: SamplingParams


def _clamp_float(value: Any, lower: float, upper: float) -> float:
    parsed_value = float(value)
    return min(max(parsed_value, lower), upper)
