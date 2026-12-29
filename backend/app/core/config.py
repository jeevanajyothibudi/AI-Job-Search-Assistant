
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Cloud database configuration
    DATABASE_URL: str = ""

    # Local database configuration
    DB_USER: str = ""
    DB_PASSWORD: str = ""
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "job_assistant"

    # Authentication configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    GREENHOUSE_BOARDS: str = "twilio,cloudflare,rubrik,stripe"
    LEVER_BOARDS: str = "Sprinto"
    ASHBY_BOARDS: str = "sarvam"
    JOBICY_ENABLED: bool = True
    HIMALAYAS_ENABLED: bool = True
    HIMALAYAS_API_KEY: str = ""

    # Mock job configuration
    MOCK_JOBS_ENABLED: bool = False

    # Telegram configuration
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_WEBHOOK_SECRET: str = ""

    # Brevo email configuration
    BREVO_API_KEY: str = ""
    BREVO_SENDER_EMAIL: str = ""
    BREVO_SENDER_NAME: str = "CareerQuest"

    # Frontend configuration
    FRONTEND_URL: str = "http://localhost:5173"

    # CORS configuration
    CORS_ORIGINS: str = (
        "http://localhost:5173,http://127.0.0.1:5173"
    )

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, value: str) -> str:
        if len(value.encode("utf-8")) < 32:
            raise ValueError(
                "SECRET_KEY must be at least 32 bytes long."
            )

        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [
            origin.strip().rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        env_file_encoding="utf-8",
        hide_input_in_errors=True
    )


settings = Settings()
