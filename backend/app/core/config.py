from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ENABLE_ACCOUNT_LIVE_INFERENCE: bool = False
    ENABLE_LEGACY_REMOTE_INFERENCE: bool = False
    ENABLE_BYOK_METADATA_CHECKS: bool = False
    GROQ_API_KEY: SecretStr | None = None
    OWNER_TOKEN: SecretStr | None = None
    SUPABASE_URL: str | None = None
    SUPABASE_PUBLISHABLE_KEY: SecretStr | None = None
    ENABLE_ACCOUNT_REGISTRATION: bool = False
    BYOK_ENCRYPTION_KEY: SecretStr | None = None
    DATABASE_URL: str = "postgresql://judge:gavel@127.0.0.1:5432/llm_court"
    CORS_ORIGINS: list[str] = []
    ENABLE_IMAGE_ANALYSIS: bool = False
    ENABLE_PRECEDENT_RETRIEVAL: bool = False

    MODEL_JUDGE: str = "openai/gpt-oss-120b"
    MODEL_PROSECUTOR: str = "openai/gpt-oss-120b"
    MODEL_DEFENSE: str = "openai/gpt-oss-20b"
    MODEL_EVIDENCE_ANALYZER: str = "qwen/qwen3.8-27b"

    PROJECT_NAME: str = "LLM Court"
    API_V1_STR: str = "/api/v1"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[3] / ".env",
        env_ignore_empty=True,
        extra="ignore",
    )


settings = Settings()
