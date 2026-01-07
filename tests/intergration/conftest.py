import asyncio
import os

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic import PostgresDsn
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker
from testcontainers.core.wait_strategies import LogMessageWaitStrategy
from testcontainers.postgres import PostgresContainer

import app.infrastructure.db as db_module
from app.infrastructure.db import get_session
from app.infrastructure.sqlalchemy_folder.models import Base


@pytest.fixture(scope="session", autouse=True)
async def setup_postgres(request):
    """
    Создает контейнер Postgres для тестов и накатывает миграции
    """
    postgres = PostgresContainer("postgres:16-alpine", dbname="test_db_exclusive")
    postgres.start()
    request.addfinalizer(postgres.stop)

    host = postgres.get_container_host_ip()
    port = postgres.get_exposed_port(5432)
    async_url = f"postgresql+asyncpg://{postgres.username}:{postgres.password}@{host}:{port}/test_db_exclusive"
    os.environ["APP_CONFIG__ENV"] = "TEST_ENV"

    os.environ["APP_CONFIG__DB__URL"] = async_url

    engine = create_async_engine(async_url)

    def run_migrations(connection):
        root_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        ini_path = os.path.join(root_dir, "alembic.ini")

        alembic_cfg = Config(ini_path)
        alembic_cfg.attributes["connection"] = connection
        command.upgrade(alembic_cfg, "head")

    async def do_upgrade():
        async with engine.begin() as conn:
            await conn.run_sync(run_migrations)

    await do_upgrade()

    return postgres


@pytest.fixture
def client(setup_postgres):
    """
    Заменяет get_session и возвращает TestClient
    """
    host = setup_postgres.get_container_host_ip()
    port = setup_postgres.get_exposed_port(5432)
    test_url = f"postgresql+asyncpg://{setup_postgres.username}:{setup_postgres.password}@{host}:{port}/test_db_exclusive"
    os.environ["APP_CONFIG__DB__URL"] = test_url

    test_engine = create_async_engine(test_url)
    TestSessionLocal = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )

    async def override_get_session():
        async with TestSessionLocal() as session:
            yield session

    from main import app

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
def get_package_create_data():
    """Фикстура для данных создания посылки (тест просил её)"""
    return {"name": "Товар", "weight": 12.87654, "type": 1, "content_price_usd": 11.333}


@pytest.fixture()
def check_test_env():
    """
    Проверка окружения
    """
    print(os.getenv("APP_CONFIG__ENV"), os.getenv("APP_CONFIG__DB__URL"))
    assert os.environ["APP_CONFIG__ENV"] == "TEST_ENV"


@pytest.fixture()
def verify_database_connection(client):
    """
    Эта проверка будет запускаться автоматически ПЕРЕД каждым тестом.
    Если база не та — тест упадет мгновенно.
    """
    response = client.get("/debug/db-name")
    assert response.status_code == 200
    assert response.json()["name"] == "test_db_exclusive", (
        f"КРИТИЧЕСКАЯ ОШИБКА: Приложение подключено к БД '{response.json()['name']}', "
        f"а ожидалось 'test_db_exclusive'!"
    )


@pytest.fixture(autouse=True)
async def clean_database(verify_database_connection):
    """
    Очищает все таблицы перед каждым тестом.
    """
    if os.environ.get("APP_CONFIG__ENV") != "TEST_ENV":
        pytest.exit("ОПАСНОСТЬ: Попытка очистки не тестовой базы данных!")

    async_url = os.environ["APP_CONFIG__DB__URL"]

    engine = create_async_engine(async_url)
    async with engine.begin() as conn:
        stmt = f"TRUNCATE TABLE packages RESTART IDENTITY CASCADE;"
        await conn.execute(text(stmt))
