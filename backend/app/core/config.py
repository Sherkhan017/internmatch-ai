"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Global application settings sourced from .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    DATABASE_URL: str = "sqlite:///./internmatch.db"

    # Auth / JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # File uploads
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # Embedding model
    EMBEDDING_MODEL: str = "intfloat/multilingual-e5-small"

    # Match scoring weights (must sum to 1.0)
    MATCH_WEIGHT_SKILLS: float = 0.40
    MATCH_WEIGHT_SEMANTIC: float = 0.30
    MATCH_WEIGHT_EXPERIENCE: float = 0.15
    MATCH_WEIGHT_LOCATION: float = 0.10
    MATCH_WEIGHT_LANGUAGE: float = 0.05

    # LLM (optional, for advanced features)
    LLM_API_KEY: str = ""
    LLM_MODEL: str = ""


settings = Settings()
