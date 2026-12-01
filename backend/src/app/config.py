"""
Tomokun Backend Configuration

This module provides application configuration using Pydantic Settings.
Configuration values can be set via environment variables or .env files.

Environment Variables:
    HOST (str): Server host address (default: "0.0.0.0")
    PORT (int): Server port (default: 8000)
    AI_BASE_URL (str): Primary OpenAI-compatible API endpoint (default: "http://localhost:8001/v1")
    AI_API_KEY (str): API key for authentication (default: "not-needed")
    STT_BASE_URL (str|None): STT service override URL (default: None)
    LLM_BASE_URL (str|None): LLM service override URL (default: None)
    TTS_BASE_URL (str|None): TTS service override URL (default: None)
    STT_MODEL (str): Whisper model name (default: "whisper-1")
    LLM_MODEL (str): Chat model name (default: "your-chat-model")
    TTS_MODEL (str): TTS model name (default: "your-tts-model")
    TTS_VOICE (str): Voice preset for TTS (default: "alloy")
    AUDIO_SAMPLE_RATE (int): Audio sample rate in Hz (default: 16000)
    SESSION_DISCONNECT_GRACE_SECONDS (int): Grace period for disconnect (default: 10)
    SESSION_MAX_DURATION_SECONDS (int): Max session duration (default: 3600)
    FRONTEND_ORIGIN (str): CORS allowed origin (default: "http://localhost:5173")
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application configuration settings.
    
    All settings can be overridden via environment variables or .env files.
    The settings are cached using lru_cache for performance.
    """
    
    # Server configuration
    host: str = "0.0.0.0"
    port: int = 8000

    # Shared OpenAI-compatible API endpoint
    ai_base_url: str = "http://localhost:8001/v1"
    ai_api_key: str = "not-needed"

    # Individual service overrides (set to None to use ai_base_url)
    stt_base_url: str | None = None
    llm_base_url: str | None = None
    tts_base_url: str | None = None

    # Model names for each service
    stt_model: str = "whisper-1"
    llm_model: str = "your-chat-model"
    tts_model: str = "your-tts-model"
    tts_voice: str = "alloy"

    # Audio configuration
    audio_sample_rate: int = 16000

    # Session management settings
    session_disconnect_grace_seconds: int = 10
    session_max_duration_seconds: int = 3600

    # Frontend CORS configuration
    frontend_origin: str = "http://localhost:5173"

    # Pydantic settings configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def effective_stt_base_url(self) -> str:
        """
        Get the STT service URL, falling back to the base URL if not specified.
        
        Returns:
            str: The STT service endpoint URL
        """
        return self.stt_base_url or self.ai_base_url

    @property
    def effective_llm_base_url(self) -> str:
        """
        Get the LLM service URL, falling back to the base URL if not specified.
        
        Returns:
            str: The LLM service endpoint URL
        """
        return self.llm_base_url or self.ai_base_url

    @property
    def effective_tts_base_url(self) -> str:
        """
        Get the TTS service URL, falling back to the base URL if not specified.
        
        Returns:
            str: The TTS service endpoint URL
        """
        return self.tts_base_url or self.ai_base_url


@lru_cache
def get_settings() -> Settings:
    """
    Get the cached settings instance.
    
    Uses LRU caching to avoid re-parsing configuration on repeated calls.
    
    Returns:
        Settings: The application configuration instance
    """
    return Settings()


# Global settings instance for use throughout the application
settings = get_settings()
