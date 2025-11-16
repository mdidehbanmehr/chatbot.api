from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = Field(default="Epiminds Chat API")
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/epiminds"
    )
    openai_api_key: str = Field(default="changeme")
    openai_model: str = Field(default="gpt-4o-,omo")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
