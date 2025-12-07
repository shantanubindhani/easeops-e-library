from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
from functools import lru_cache

load_dotenv()


class AppSettings(BaseSettings):
    DB_URL: str = "postgresql://root:password123@localhost"
    SECRET_KEY: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings():
    return AppSettings()


settings = get_settings()
