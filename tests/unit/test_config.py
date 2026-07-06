from app.core.config import Settings


def test_settings_reads_environment_values(monkeypatch) -> None:
    monkeypatch.setenv("LLM_BASE_URL", "http://localhost:8088/v1")
    monkeypatch.setenv("DEFAULT_TEMPERATURE", "0.25")
    monkeypatch.setenv("LLM_GPU_LAYERS", "9")

    loaded_settings = Settings()

    assert loaded_settings.llm_base_url_text == "http://localhost:8088/v1"
    assert loaded_settings.default_temperature == 0.25
    assert loaded_settings.llm_gpu_layers == 9
