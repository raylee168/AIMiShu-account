from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    service_name: str = "aixiaomi-account"
    database_url: str = "mysql+pymysql://root@127.0.0.1:3306/account_db?charset=utf8mb4"
    initial_trial_tokens: int = 300_000
    token_per_yuan: int = 100_000
    min_recharge_yuan: int = 10
    default_album_count: int = 2
    trigger_window_minutes: int = 10
    trigger_photo_threshold: int = 6
    single_task_freeze_limit: int = 300_000
    daily_auto_consume_limit: int = 1_000_000
    monthly_auto_consume_limit: int = 100_000_000

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
