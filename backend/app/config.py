from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    postgres_user: str = "penquill"
    postgres_password: str = "changeme"
    postgres_db: str = "penquill"
    postgres_host: str = "db"
    postgres_port: int = 5432

    secret_key: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    backend_cors_origins: str = "http://localhost:8080"

    log_level: str = "INFO"

    admin_user: str = "admin"
    admin_password: str = "changeme"

    ai_provider: str = "claude"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-5"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"

    templates_dir: str = "/data/templates"
    assets_dir: str = "/data/assets"
    max_upload_size_mb: int = 25

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
