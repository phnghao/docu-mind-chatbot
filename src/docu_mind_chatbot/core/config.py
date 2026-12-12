from functools import lru_cache
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")

    # PostgreSQL
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="rag_db")
    postgres_user: str = Field(default="rag_user")
    postgres_password: str = Field(default="change_me_in_env")

    # Qdrant
    qdrant_host: str = Field(default="localhost")
    qdrant_port: int = Field(default=6333)
    qdrant_api_key: str | None = Field(default=None)
    qdrant_collection: str = Field(default="documents")

    # LLM Primary & Fallback Configuration
    gemini_api_key: str = Field(...)
    primary_model: str = Field(default="gemini-2.5-flash")

    enable_llm_fallback: bool = Field(default=False)
    fallback_provider: str = Field(default="openrouter")
    fallback_base_url: str | None = Field(default="https://openrouter.ai/api/v1")
    fallback_model: str = Field(default="meta-llama/llama-3.3-70b-instruct:free")
    fallback_api_key: str | None = Field(default=None)

    @model_validator(mode="after")
    def validate_fallback_config(self) -> "Settings":
        if self.enable_llm_fallback and not (self.fallback_api_key and self.fallback_api_key.strip()):
            raise ValueError(
                "FALLBACK_API_KEY is required when ENABLE_LLM_FALLBACK is true."
            )
        return self

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()