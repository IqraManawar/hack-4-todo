"""Application configuration settings."""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database (default to SQLite for local development)
    DATABASE_URL: str = "sqlite:///./todos.db"

    # JWT Settings
    JWT_SECRET: str = "dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 1

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    # Debug
    DEBUG: bool = True

    # Phase III: OpenAI Settings
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    MAX_CONVERSATION_MESSAGES: int = 20

    # Phase V: Event-Driven Architecture
    NATS_URL: str = ""  # e.g., "nats://nats:4222"
    EVENTS_ENABLED: bool = False

    # Phase V: Observability
    PROMETHEUS_ENABLED: bool = False
    JAEGER_ENABLED: bool = False
    JAEGER_ENDPOINT: str = ""  # e.g., "http://jaeger:14268/api/traces"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"  # "json" or "text"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore unknown environment variables


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
