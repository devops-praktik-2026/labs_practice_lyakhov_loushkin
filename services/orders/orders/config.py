"""Настройки сервиса заказов."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "orders"

    # По умолчанию SQLite (для локальных тестов).
    # В compose.yaml подставляется PostgreSQL.
    database_url: str = "sqlite:///./orders.db"

    accounts_url: str = "http://localhost:8001"
    accounts_timeout_seconds: float = 2.0


settings = Settings()
