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
    # A session can be renewed (POST /auth/refresh) while it is active, but never beyond this age since login.
    SESSION_MAX_AGE_HOURS: int = 168
    AUTH_REFRESH_MAX_PER_USER: int = 60  # per rate-limit window
    
    # AI
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-opus-5-5")
    
    # AI content generation (Anthropic is the approved provider; "fake" is for local development and tests only)
    CONTENT_PROVIDER: str = os.getenv("CONTENT_PROVIDER", "anthropic")
    CONTENT_MAX_OUTPUT_TOKENS: int = int(os.getenv("CONTENT_MAX_OUTPUT_TOKENS", "4000"))
    CONTENT_TIMEOUT_SECONDS: float = float(os.getenv("CONTENT_TIMEOUT_SECONDS", "60"))
    CONTENT_MAX_RETRIES: int = int(os.getenv("CONTENT_MAX_RETRIES", "2"))
    CONTENT_MAX_GENERATIONS_PER_HOUR: int = int(os.getenv("CONTENT_MAX_GENERATIONS_PER_HOUR", "20"))

    # AI Mentor (provider-neutral; "rule_based" needs no external service)
    MENTOR_PROVIDER: str = os.getenv("MENTOR_PROVIDER", "rule_based")
    MENTOR_MAX_MESSAGES_PER_HOUR: int = int(os.getenv("MENTOR_MAX_MESSAGES_PER_HOUR", "30"))
    MENTOR_MAX_MESSAGES_PER_SESSION: int = 100
    MENTOR_HISTORY_TURNS: int = 6

    # Authentication rate limits (in-memory, per process)
    AUTH_WINDOW_SECONDS: int = 900
    AUTH_LOGIN_MAX_FAILURES_PER_EMAIL: int = 5
    AUTH_LOGIN_MAX_ATTEMPTS_PER_IP: int = 30
    AUTH_REGISTER_MAX_PER_IP: int = 10
    AUTH_TRUST_PROXY_HEADERS: bool = False
    AUTH_FORGOT_MAX_PER_IP: int = 10
    AUTH_FORGOT_MAX_PER_EMAIL: int = 3
    AUTH_TOKEN_ATTEMPTS_MAX_PER_IP: int = 30  # verify-email / reset-password submissions
    AUTH_RESEND_MAX_PER_USER: int = 3

    # Account e-mails (verification, password reset). "console" prints them (development), "file" writes them to
    # EMAIL_OUTBOX_DIR (end-to-end tests), "smtp" sends them, "fake" keeps them in memory (unit tests).
    EMAIL_PROVIDER: str = os.getenv("EMAIL_PROVIDER", "console")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "System Design Quest <no-reply@localhost>")
    EMAIL_OUTBOX_DIR: str = os.getenv("EMAIL_OUTBOX_DIR", "")
    SMTP_HOST: str = os.getenv("SMTP_HOST", "")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_STARTTLS: bool = os.getenv("SMTP_STARTTLS", "true").lower() != "false"
    APP_BASE_URL: str = os.getenv("APP_BASE_URL", "http://localhost:3000")  # public address of the web app, used in links
    EMAIL_VERIFY_TTL_HOURS: int = 24
    PASSWORD_RESET_TTL_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        # The shared .env.example also holds frontend-only keys (API_URL, ...): ignore them here.
        extra = "ignore"

settings = Settings()

if settings.ENVIRONMENT == "production" and settings.SECRET_KEY == "dev-secret-key-change-in-production":
    raise RuntimeError("SECRET_KEY must be set to a secure value in production")

if settings.ENVIRONMENT == "production" and settings.CONTENT_PROVIDER == "fake":
    raise RuntimeError("CONTENT_PROVIDER=fake is for development and tests only")

if settings.ENVIRONMENT == "production" and settings.EMAIL_PROVIDER != "smtp":
    raise RuntimeError("EMAIL_PROVIDER must be 'smtp' in production (console/file/fake keep tokens readable)")
