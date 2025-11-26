from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_url: str = "http://localhost:8000"
    api_limit: int = 100

    db_dsn: str = "postgresql://postgres:postgres@localhost:5432/postgres"


def get_settings() -> Settings:
    return Settings()
