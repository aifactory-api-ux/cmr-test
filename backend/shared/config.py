"""Environment variable validation and configuration."""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator


class Settings(BaseSettings):
    DATABASE_URL: str = Field(default="sqlite:///./cmr_test.db", description="SQLite database URL")
    SQLALCHEMY_ECHO: bool = Field(default=False, description="Echo SQL queries")
    SECRET_KEY: str = Field(..., description="Secret key for JWT tokens")
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="Token expiration in minutes")
    ALLOWED_ORIGINS: str = Field(default="http://localhost:5173,http://localhost:3000", description="CORS allowed origins")
    AI_API_URL: str = Field(..., description="External AI API URL")
    AI_API_KEY: str = Field(..., description="External AI API key")
    AI_MODEL: str = Field(default="gpt-4o-mini", description="AI model to use")
    AI_TIMEOUT: int = Field(default=30, description="AI API timeout in seconds")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    VERSION: str = Field(default="1.0.0", description="API version")

    @field_validator("ALLOWED_ORIGINS")
    @classmethod
    def validate_allowed_origins(cls, v: str) -> str:
        origins = [origin.strip() for origin in v.split(",")]
        return ",".join(origins)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "allow"


def get_settings() -> Settings:
    """Get application settings with validation."""
    required_vars = ["SECRET_KEY", "AI_API_URL", "AI_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        raise ValueError(
            f"Missing required environment variables: {', '.join(missing_vars)}. "
            f"Please set these variables in .env file."
        )

    return Settings()


settings: Optional[Settings] = None


def init_config() -> Settings:
    """Initialize and validate configuration. Fails fast if required vars missing."""
    global settings
    settings = get_settings()
    return settings


def get_config() -> Settings:
    """Get current settings or initialize if not set."""
    global settings
    if settings is None:
        settings = get_settings()
    return settings