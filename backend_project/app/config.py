import logging
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger("app.config")

_DEFAULT_JWT_SECRET = "super-secret-jwt-key-change-in-production-ai-mentor"


class Settings(BaseSettings):
    # ===========================
    # Project Settings
    # ===========================
    PROJECT_NAME: str = "AI Innovation Mentor Backend"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # ===========================
    # MongoDB Settings
    # ===========================
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "ai_innovation_mentor"

    # ===========================
    # JWT Settings
    # ===========================
    JWT_SECRET_KEY: str = _DEFAULT_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # ===========================
    # External Integrations
    # ===========================
    RAG_SERVICE_URL: str = "http://localhost:8001"

    # Gemini Configuration
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.8-flash"

    # ===========================
    # CORS
    # ===========================
    CORS_ORIGINS: Union[str, List[str]] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()

if settings.JWT_SECRET_KEY == _DEFAULT_JWT_SECRET:
    logger.warning(
        "Using default JWT_SECRET_KEY. Set a strong random secret in .env before deploying."
    )