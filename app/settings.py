from pydantic import BaseModel, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Postgres(BaseModel):
    url: PostgresDsn = "postgresql+asyncpg://user:password@localhost:5433/delivery_service"  # type: ignore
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
    CELERY_BROKER_URL: str = "amqp://guest:guest@localhost:5672//"


class ExchangeAPI(BaseModel):
    url: str = "https://www.cbr-xml-daily.ru/daily_json.js"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env",),  # TODO add base dir
        case_sensitive=False,
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__",
    )

    db: Postgres = Postgres()
    cookie: Cookie = Cookie()
    celery: CeleryService = CeleryService()
    ex_api: ExchangeAPI = ExchangeAPI()


settings = Settings()
