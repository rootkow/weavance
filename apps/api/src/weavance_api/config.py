from functools import lru_cache
from typing import Annotated, Literal

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WEAVANCE_", env_file=".env")

    environment: str = "local"
    database_url: str = "postgresql+asyncpg://weavance:weavance@localhost:5432/weavance"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    log_format: Literal["auto", "console", "json"] = "auto"
    recommendation_strategy: Literal[
        "deterministic",
        "model_assisted_impact_effort",
    ] = "deterministic"
    openai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("WEAVANCE_OPENAI_API_KEY", "OPENAI_API_KEY"),
    )
    openai_model: str = "gpt-5.6-luna"
    openai_timeout_seconds: Annotated[float, Field(gt=0, le=60)] = 10


@lru_cache
def get_settings() -> Settings:
    return Settings()
