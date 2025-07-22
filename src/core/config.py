from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator
from typing import Optional, List
import os


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application Settings
    app_name: str = Field(default="character-live-mvp", env="APP_NAME")
    app_env: str = Field(default="development", env="APP_ENV")
    debug: bool = Field(default=False, env="DEBUG")
    secret_key: str = Field(..., env="SECRET_KEY")

    # API Server
    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")

    # MongoDB
    mongodb_uri: str = Field(default="mongodb://localhost:27017", env="MONGODB_URI")
    mongodb_database: str = Field(default="character_live_mvp", env="MONGODB_DATABASE")
    mongodb_username: Optional[str] = Field(default=None, env="MONGODB_USERNAME")
    mongodb_password: Optional[str] = Field(default=None, env="MONGODB_PASSWORD")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    redis_db: int = Field(default=0, env="REDIS_DB")
    redis_password: Optional[str] = Field(default=None, env="REDIS_PASSWORD")

    # GitHub Integration
    github_token: Optional[str] = Field(default=None, env="GITHUB_TOKEN")
    github_org: Optional[str] = Field(default=None, env="GITHUB_ORG")
    github_repo: Optional[str] = Field(default=None, env="GITHUB_REPO")

    # Linear Integration
    linear_api_key: Optional[str] = Field(default=None, env="LINEAR_API_KEY")
    linear_team_id: Optional[str] = Field(default=None, env="LINEAR_TEAM_ID")

    # Context7 Integration
    context7_api_key: Optional[str] = Field(default=None, env="CONTEXT7_API_KEY")
    context7_base_url: str = Field(default="https://api.context7.com", env="CONTEXT7_BASE_URL")
    context7_workspace_id: Optional[str] = Field(default=None, env="CONTEXT7_WORKSPACE_ID")

    # TaskmasterAI Integration
    taskmasterai_api_key: Optional[str] = Field(default=None, env="TASKMASTERAI_API_KEY")
    taskmasterai_base_url: str = Field(default="https://api.taskmasterai.com", env="TASKMASTERAI_BASE_URL")
    taskmasterai_project_id: Optional[str] = Field(default=None, env="TASKMASTERAI_PROJECT_ID")

    # Celery Settings
    celery_broker_url: str = Field(default="redis://localhost:6379/0", env="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/0", env="CELERY_RESULT_BACKEND")

    # Sentry
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")

    # Supabase
    supabase_url: Optional[str] = Field(default=None, env="SUPABASE_URL")
    supabase_key: Optional[str] = Field(default=None, env="SUPABASE_KEY")
    supabase_service_key: Optional[str] = Field(default=None, env="SUPABASE_SERVICE_KEY")

    # LangChain / OpenAI
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    langchain_tracing_v2: bool = Field(default=False, env="LANGCHAIN_TRACING_V2")
    langchain_endpoint: str = Field(default="https://api.smith.langchain.com", env="LANGCHAIN_ENDPOINT")
    langchain_api_key: Optional[str] = Field(default=None, env="LANGCHAIN_API_KEY")
    langchain_project: str = Field(default="character-live-mvp", env="LANGCHAIN_PROJECT")

    # Vercel
    vercel_token: Optional[str] = Field(default=None, env="VERCEL_TOKEN")

    @validator("app_env")
    def validate_app_env(cls, v):
        allowed_envs = ["development", "staging", "production", "test"]
        if v not in allowed_envs:
            raise ValueError(f"app_env must be one of {allowed_envs}")
        return v

    @validator("log_level")
    def validate_log_level(cls, v):
        allowed_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in allowed_levels:
            raise ValueError(f"log_level must be one of {allowed_levels}")
        return v.upper()

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_test(self) -> bool:
        return self.app_env == "test"


# Create global settings instance
settings = Settings()