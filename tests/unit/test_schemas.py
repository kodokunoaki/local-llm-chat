from app.schemas import ChatMessage, ChatRole, SamplingParams


def test_sampling_params_clamps_temperature_to_valid_range() -> None:
    params = SamplingParams(temperature=3.0)

    assert params.temperature == 2.0


def test_sampling_params_clamps_probabilities_to_valid_range() -> None:
    params = SamplingParams(top_p=-0.2, min_p=2.5)

    assert params.top_p == 0.0
    assert params.min_p == 1.0


def test_chat_message_serializes_to_openai_shape() -> None:
    message = ChatMessage(role=ChatRole.USER, content="Hello")

    assert message.to_openai() == {"role": "user", "content": "Hello"}
