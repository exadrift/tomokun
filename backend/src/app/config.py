
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8000

    # Shared OpenAI-compatible API
    ai_base_url: str = "http://localhost:8001/v1"
    ai_api_key: str = "not-needed"

    # Individual service overrides
    stt_base_url: str | None = None
    llm_base_url: str | None = None
    tts_base_url: str | None = None

    # Models
    stt_model: str = "whisper-1"
    llm_model: str = "your-chat-model"
    tts_model: str = "your-tts-model"
    tts_voice: str = "alloy"

    # Audio
    audio_sample_rate: int = 16000

    # Session management
    session_disconnect_grace_seconds: int = 10
    session_max_duration_seconds: int = 3600

    # Frontend
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def effective_stt_base_url(self) -> str:
        return self.stt_base_url or self.ai_base_url

    @property
    def effective_llm_base_url(self) -> str:
        return self.llm_base_url or self.ai_base_url

    @property
    def effective_tts_base_url(self) -> str:
        return self.tts_base_url or self.ai_base_url


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
