"""Configuration management for Marlow AI."""

from typing import Optional
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Marlow AI application settings loaded from environment or .env file."""

    # API Keys & Multi-Provider LLM Routing
    gemini_api_key: Optional[str] = Field(default=None, alias="GEMINI_API_KEY")
    hf_token: Optional[str] = Field(default=None, alias="HF_TOKEN")
    hf_inference_timeout: int = Field(default=60, alias="HF_INFERENCE_TIMEOUT")
    hf_max_retries: int = Field(default=2, alias="HF_MAX_RETRIES")
    hf_fallback_enabled: bool = Field(default=True, alias="HF_FALLBACK_ENABLED")
    hf_primary_recovery_enabled: bool = Field(default=True, alias="HF_PRIMARY_RECOVERY_ENABLED")

    # Authentication, GitHub & Google OAuth Integration
    auth_secret: Optional[str] = Field(default=None, alias="MARLOW_AUTH_SECRET")
    github_client_id: Optional[str] = Field(default=None, alias="GITHUB_CLIENT_ID")
    github_client_secret: Optional[str] = Field(default=None, alias="GITHUB_CLIENT_SECRET")
    github_redirect_uri: str = Field(
        default="http://localhost:8000/api/auth/github/callback",
        alias="GITHUB_REDIRECT_URI",
    )
    google_client_id: Optional[str] = Field(default=None, alias="GOOGLE_CLIENT_ID")
    google_client_secret: Optional[str] = Field(default=None, alias="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(
        default="http://localhost:8000/api/auth/google/callback",
        alias="GOOGLE_REDIRECT_URI",
    )

    # Server configuration
    host: str = Field(default="0.0.0.0", alias="MARLOW_HOST")
    port: int = Field(default=8000, alias="MARLOW_PORT")
    ws_port: int = Field(default=7878, alias="MARLOW_WS_PORT")

    # Storage paths and databases
    data_dir: Path = Field(default=Path("./data"))
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/marlow.db",
        alias="DATABASE_URL"
    )
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    qdrant_host: str = Field(default="localhost", alias="QDRANT_HOST")
    qdrant_port: int = Field(default=6333, alias="QDRANT_PORT")
    qdrant_local_path: str = Field(default="./data/qdrant_storage", alias="QDRANT_LOCAL_PATH")

    # Safety policies
    allow_unrestricted_bash: bool = Field(default=False, alias="ALLOW_UNRESTRICTED_BASH")
    git_isolate_worktrees: bool = Field(default=True, alias="GIT_ISOLATE_WORKTREES")
    require_human_merge_approval: bool = Field(default=True, alias="REQUIRE_HUMAN_MERGE_APPROVAL")

    # Default model assignments
    default_gemini_lead_model: str = "gemini-4-argon"
    default_gemini_flash_model: str = "gemini-3.8-flash"
    default_hf_provider: str = "featherless-ai"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()


def get_settings() -> Settings:
    """Return the global Settings instance."""
    return settings

