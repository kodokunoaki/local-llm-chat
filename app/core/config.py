from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_host: str = "0.0.0.0"
    app_port: int = Field(default=8080, ge=1, le=65535)
    llm_base_url: HttpUrl = HttpUrl("http://llm:8080/v1")
    llm_api_key: str = "local-llm-chat"
    llm_request_timeout_seconds: float = Field(default=120.0, gt=0)

    model_repo: str = "Qwen/Qwen2.5-3B-Instruct-GGUF"
    model_file: str = "qwen2.5-3b-instruct-q4_k_m.gguf"
    model_name: str = "Qwen2.5-3B-Instruct Q4_K_M"
    llm_context_size: int = Field(default=4096, ge=512)
    llm_gpu_layers: int = Field(default=18, ge=0)
    llm_host_port: int = Field(default=8081, ge=1, le=65535)

    default_temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    default_top_p: float = Field(default=0.9, ge=0.0, le=1.0)
    default_min_p: float = Field(default=0.05, ge=0.0, le=1.0)

    @property
    def llm_base_url_text(self) -> str:
        return str(self.llm_base_url).rstrip("/")


settings = Settings()
