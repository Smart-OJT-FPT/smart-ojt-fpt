"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for SmartOJT AI-Service."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SmartOJT AI-Service"
    app_version: str = "1.0.0"
    log_level: str = "INFO"

    internal_api_key: str = "dev-internal-key"

    gemini_api_key: str = ""
    gemini_api_keys: str = ""
    gemini_model: str = "gemini-3.8-flash"
    gemini_embedding_model: str = "gemini-embedding-001"
    embedding_dimension: int = 768

    qdrant_url: str = "http://qdrant:6333"
    qdrant_api_key: str = ""
    qdrant_collection: str = "smartojt_knowledge"
    qdrant_cv_collection: str = "smartojt_cvs"

    ai_request_timeout_seconds: float = 15.0
    pdf_download_timeout_seconds: float = 10.0
    max_pdf_size_bytes: int = 10 * 1024 * 1024  # 10 MB per NFR

    # Voice & Mock Interview Harness settings
    stt_provider: str = "groq"  # groq | openai
    stt_api_key: str = ""
    stt_model: str = "whisper-large-v3-turbo"
    tts_provider: str = "edge"  # azure | elevenlabs | edge
    tts_api_key: str = ""
    tts_region: str = "southeastasia"
    tts_voice_vi: str = "vi-VN-HoaiMyNeural"
    tts_voice_en: str = "en-US-AvaMultilingualNeural"
    max_audio_size_bytes: int = 10 * 1024 * 1024  # 10 MB
    mock_interview_max_turns: int = 5
    mock_interview_max_followups: int = 0

    def get_gemini_api_keys(self) -> list[str]:
        """Return deduplicated ordered list of configured Gemini API keys."""
        raw_parts: list[str] = []
        for raw in (self.gemini_api_key, self.gemini_api_keys):
            if raw:
                raw_parts.extend(part.strip() for part in raw.split(","))
        return list(dict.fromkeys(k for k in raw_parts if k))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
