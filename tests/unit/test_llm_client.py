from app.llm_client import LLMClient
from app.schemas import ChatMessage, ChatRole, SamplingParams


def test_build_chat_payload_uses_openai_compatible_shape() -> None:
    client = LLMClient(
        base_url="http://localhost:8080/v1",
        api_key="test-key",
        model="test-model",
        timeout=1.0,
    )
    messages = [ChatMessage(role=ChatRole.USER, content="Write a haiku")]
    sampling = SamplingParams(temperature=0.4, top_p=0.8, min_p=0.03)

    payload = client.build_chat_payload(messages, sampling)

    assert payload == {
        "model": "test-model",
        "messages": [{"role": "user", "content": "Write a haiku"}],
        "temperature": 0.4,
        "top_p": 0.8,
        "stream": True,
        "extra_body": {"min_p": 0.03},
    }
