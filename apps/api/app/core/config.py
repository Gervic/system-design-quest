import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://system_design:dev_password@localhost:5432/system_design_db"
    )
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "System Design Quest"
    
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # Auth
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5")
    
    # AI Mentor (provider-neutral; "rule_based" needs no external service)
    MENTOR_PROVIDER: str = os.getenv("MENTOR_PROVIDER", "rule_based")
    MENTOR_MAX_MESSAGES_PER_HOUR: int = int(os.getenv("MENTOR_MAX_MESSAGES_PER_HOUR", "30"))
    MENTOR_MAX_MESSAGES_PER_SESSION: int = 100
    MENTOR_HISTORY_TURNS: int = 6

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

if settings.ENVIRONMENT == "production" and settings.SECRET_KEY == "dev-secret-key-change-in-production":
    raise RuntimeError("SECRET_KEY must be set to a secure value in production")
