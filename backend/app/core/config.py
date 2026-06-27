"""
Application Configuration

Centralized configuration management using Pydantic Settings.
All environment variables are loaded and validated here.
"""

from functools import lru_cache
from typing import Any

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    ENVIRONMENT: str = Field(default="development", description="Running environment")
    DEBUG: bool = Field(default=False, description="Debug mode")
    APP_NAME: str = Field(default="English AI Communication App")
    APP_VERSION: str = Field(default="1.0.0")
    SECRET_KEY: str = Field(..., description="Application secret key")
    API_V1_PREFIX: str = Field(default="/api/v1")

    # Server
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    WORKERS: int = Field(default=1)
    RELOAD: bool = Field(default=False)

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/speakeasy_dev",
        description="PostgreSQL connection URL",
    )
    DATABASE_POOL_SIZE: int = Field(default=20)
    DATABASE_MAX_OVERFLOW: int = Field(default=10)
    DATABASE_POOL_TIMEOUT: int = Field(default=30)
    DATABASE_POOL_RECYCLE: int = Field(default=1800)
    DATABASE_ECHO: bool = Field(default=False)

    # Redis
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL",
    )
    REDIS_PASSWORD: str | None = Field(default=None)

    # JWT Authentication
    JWT_SECRET_KEY: str = Field(..., description="JWT signing key")
    JWT_ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)

    # ========================================
    # AI Provider Selection
    # ========================================
    STT_PROVIDER: str = Field(default="deepgram", description="STT provider: deepgram, whisper")
    LLM_PROVIDER: str = Field(default="openai", description="LLM provider: openai, anthropic")
    TTS_PROVIDER: str = Field(default="elevenlabs", description="TTS provider: elevenlabs, azure")

    # ========================================
    # AI Services - API Keys
    # ========================================
    # OpenAI (LLM + Whisper STT)
    OPENAI_API_KEY: str | None = Field(default=None)
    OPENAI_MODEL: str = Field(default="gpt-4o", description="OpenAI model to use")
    OPENAI_TEMPERATURE: float = Field(default=0.7, description="LLM temperature")
    OPENAI_MAX_TOKENS: int = Field(default=500, description="Max tokens for response")

    # Anthropic (Alternative LLM)
    ANTHROPIC_API_KEY: str | None = Field(default=None)
    ANTHROPIC_MODEL: str = Field(default="claude-3-5-sonnet-20240620")

    # Deepgram (STT)
    DEEPGRAM_API_KEY: str | None = Field(default=None)
    DEEPGRAM_MODEL: str = Field(default="nova-2", description="Deepgram model")

    # ElevenLabs (TTS)
    ELEVENLABS_API_KEY: str | None = Field(default=None)
    ELEVENLABS_VOICE_ID: str = Field(
        default="EXAVITQu4vr4xnSDxMaL",
        description="Default ElevenLabs voice ID (Sarah)"
    )
    ELEVENLABS_MODEL: str = Field(default="eleven_turbo_v2_5", description="ElevenLabs model")

    # Azure (Pronunciation Assessment - Optional)
    AZURE_SPEECH_KEY: str | None = Field(default=None)
    AZURE_SPEECH_REGION: str = Field(default="eastus")

    # ========================================
    # Cloudflare R2 Storage (S3-compatible)
    # ========================================
    R2_ACCOUNT_ID: str | None = Field(default=None, description="Cloudflare account ID")
    R2_ACCESS_KEY_ID: str | None = Field(default=None, description="R2 API access key")
    R2_SECRET_ACCESS_KEY: str | None = Field(default=None, description="R2 API secret key")
    R2_BUCKET_NAME: str = Field(default="speakeasy", description="R2 bucket name")
    R2_PUBLIC_URL: str | None = Field(default=None, description="R2 public URL for CDN access")

    @property
    def r2_endpoint_url(self) -> str | None:
        """Get R2 S3-compatible endpoint URL."""
        if self.R2_ACCOUNT_ID:
            return f"https://{self.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
        return None

    # AWS (kept for future use)
    AWS_ACCESS_KEY_ID: str | None = Field(default=None)
    AWS_SECRET_ACCESS_KEY: str | None = Field(default=None)
    AWS_REGION: str = Field(default="ap-south-1")
    S3_BUCKET_AUDIO: str = Field(default="speakeasy-audio-dev")
    S3_BUCKET_STATIC: str = Field(default="speakeasy-static-dev")

    # Firebase
    FIREBASE_CREDENTIALS_PATH: str | None = Field(default=None)

    # Email (AWS SES)
    SES_SENDER_EMAIL: str = Field(default="noreply@yourdomain.com")

    # Payment - Razorpay
    RAZORPAY_KEY_ID: str | None = Field(default=None)
    RAZORPAY_KEY_SECRET: str | None = Field(default=None)

    # Payment - Stripe
    STRIPE_SECRET_KEY: str | None = Field(default=None)
    STRIPE_WEBHOOK_SECRET: str | None = Field(default=None)

    # Sentry
    SENTRY_DSN: str | None = Field(default=None)

    # CORS
    CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"]
    )

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=100)
    RATE_LIMIT_PER_HOUR: int = Field(default=5000)

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> list[str]:
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            import json

            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.ENVIRONMENT.lower() == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.ENVIRONMENT.lower() == "production"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.ENVIRONMENT.lower() == "testing"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
