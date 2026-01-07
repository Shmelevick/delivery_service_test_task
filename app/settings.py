import os
from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Postgres(BaseModel):
    url: str = "postgresql+asyncpg://user:password@localhost:5433/delivery_service"  # type: ignore
    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 50
    max_overflow: int = 10

    naming_convention: dict[str, str] = {
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }


class Cookie(BaseModel):
    session_cookie_name: str = "session_id"
    max_age: int = 10 * 24 * 60 * 60  # 10 дней


class CeleryService(BaseModel):
    celery_broker_url: str = "amqp://guest:guest@localhost:5672//"
    beat_schedule: int = 5 * 60  # 5 минут


class ExchangeAPI(BaseModel):
    url: str = "https://www.cbr-xml-daily.ru/daily_json.js"
    timeout: int = 10


class RedisService(BaseModel):
    host: str = "localhost"
    port: int = 6379
    ttl: int = 30 * 60  # 30 минут
    exchange_key: str = "usd_to_rub"
    decode_responses: bool = True


class Log(BaseModel):
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env",),
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__",
    )

    db: Postgres = Postgres()
    cookie: Cookie = Cookie()
    celery: CeleryService = CeleryService()
    ex_api: ExchangeAPI = ExchangeAPI()
    redis: RedisService = RedisService()
    log: Log = Log()


@lru_cache
def get_settings():
    return Settings()
