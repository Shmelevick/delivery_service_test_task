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

# from app.settings import get_settings

# settings = get_settings()


@pytest.fixture(scope="session", autouse=True)
async def setup_postgres(request):
    # global settings
    # 1. Запуск контейнера
    postgres = PostgresContainer("postgres:16-alpine", dbname="test_db_exclusive")
    postgres.start()
    request.addfinalizer(postgres.stop)

    # 2. Формируем URL (обязательно с асинхронным драйвером)
    host = postgres.get_container_host_ip()
    port = postgres.get_exposed_port(5432)
    async_url = f"postgresql+asyncpg://{postgres.username}:{postgres.password}@{host}:{port}/test_db_exclusive"
    os.environ["APP_CONFIG__ENV"] = "TEST_ENV"

    # settings.db.url = async_url
    os.environ["APP_CONFIG__DB__URL"] = async_url

    # 3. Создаем асинхронный Engine
    engine = create_async_engine(async_url)

    # 4. Функция для запуска миграций внутри асинхронного цикла
    def run_migrations(connection):
        root_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        ini_path = os.path.join(root_dir, "alembic.ini")

        alembic_cfg = Config(ini_path)
        # Передаем живое соединение в атрибуты, чтобы env.py его подхватил
        alembic_cfg.attributes["connection"] = connection
        command.upgrade(alembic_cfg, "head")

    # 5. Запускаем миграции (SQLAlchemy требует обертку для синхронного запуска в асинхронном движке)
    async def do_upgrade():
        async with engine.begin() as conn:
            await conn.run_sync(run_migrations)

    # Запускаем асинхронную задачу в текущем цикле событий
    await do_upgrade()

    return postgres


@pytest.fixture
def client(setup_postgres):
    # 1. Получаем URL из контейнера, который уже запущен
    host = setup_postgres.get_container_host_ip()
    port = setup_postgres.get_exposed_port(5432)
    # Используем dbname="test_db_exclusive" (тот, что указали в PostgresContainer)
    test_url = f"postgresql+asyncpg://{setup_postgres.username}:{setup_postgres.password}@{host}:{port}/test_db_exclusive"
    os.environ["APP_CONFIG__DB__URL"] = test_url

    # 2. Создаем тестовый движок и фабрику сессий
    test_engine = create_async_engine(test_url)
    TestSessionLocal = async_sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )

    # 3. Переопределяем зависимость get_session
    async def override_get_session():
        async with TestSessionLocal() as session:
            yield session

    from main import app

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as c:
        yield c

    # 4. Очищаем переопределения после теста
    app.dependency_overrides.clear()


@pytest.fixture
def get_package_create_data():
    """Фикстура для данных создания посылки (тест просил её)"""
    return {"name": "Товар", "weight": 12.87654, "type": 1, "content_price_usd": 11.333}


@pytest.fixture()  # TODO удалить
def check_test_env():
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
    # 1. Сначала железная проверка безопасности
    if os.environ.get("APP_CONFIG__ENV") != "TEST_ENV":
        pytest.exit("ОПАСНОСТЬ: Попытка очистки не тестовой базы данных!")

    # 2. Очищаем таблицы

    async_url = os.environ["APP_CONFIG__DB__URL"]

    # 3. Создаем асинхронный Engine
    engine = create_async_engine(async_url)
    async with engine.begin() as conn:
        stmt = f"TRUNCATE TABLE packages RESTART IDENTITY CASCADE;"
        await conn.execute(text(stmt))
