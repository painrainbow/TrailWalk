"""
Настройки приложения из переменных окружения.

Читаются из .env (см. .env.example). Используем pydantic-settings.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Подключение к PostgreSQL (asyncpg).
    # Формат: postgresql+asyncpg://user:password@host:port/dbname
    database_url: str = (
        "postgresql+asyncpg://trailwalk:trailwalk@localhost:5432/trailwalk"
    )

    # Режим отладки (влияет на логи и /docs).
    debug: bool = True

    # Название приложения (для OpenAPI).
    app_name: str = "TrailWalk API"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


settings = Settings()