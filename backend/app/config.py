"""Application configuration."""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://suivibf:suivibf@localhost:5432/suivibf",
        alias="DATABASE_URL",
    )

    # JWT
    secret_key: str = Field(default="dev-secret-change-in-production", alias="SECRET_KEY")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24h
    refresh_token_expire_days: int = 30

    # SMS (Orange BF / Twilio fallback)
    sms_provider: str = Field(default="mock", alias="SMS_PROVIDER")
    sms_api_key: str = Field(default="", alias="SMS_API_KEY")
    sms_sender: str = Field(default="SuiviBF", alias="SMS_SENDER")

    # App
    app_name: str = "SuiviBF"
    debug: bool = Field(default=True, alias="DEBUG")

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
