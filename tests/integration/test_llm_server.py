import os

import pytest

from app.llm_client import LLMClient


@pytest.mark.integration
@pytest.mark.skipif(
    not os.getenv("RUN_LLM_INTEGRATION"),
    reason="Set RUN_LLM_INTEGRATION=1 with a running llama.cpp server.",
)
async def test_llm_server_exposes_models() -> None:
    client = LLMClient(base_url="http://localhost:8081/v1")

    status = await client.status()

    assert status.connected
