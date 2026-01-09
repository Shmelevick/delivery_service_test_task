import os
import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from loguru import logger
from sqlalchemy import text

from app.infrastructure.db import engine, get_redis_client
from app.presentation.routers.debug import router as debug_router
from app.presentation.routers.routers import router as package_router
from app.settings import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.debug("Окружение в lifespan:{}", os.getenv("APP_CONFIG__ENV"))
    logger.debug("URL postgres:{}", settings.db.url)
    logger.debug("Redis_host:{}", settings.redis.host)

    # Тестовое окружение
    if os.getenv("APP_CONFIG__ENV") == "TEST_ENV":
        logger.info("Тестовое окружение в lifespan!")
        yield

    # Продовое окружение
    else:
        logger.info("Запуск продового lifespan...")

        # Проверка Postgres
        try:
            logger.info(f"Engine пытается подключиться к: {engine.url}")
            async with engine.connect() as conn:
                db_name = await conn.scalar(text("SELECT current_database()"))
            logger.success("Подключение к PostgreSQL установлено, имя БД: {}", db_name)
        except Exception as e:
            logger.critical(f"Ошибка подключения к PostgreSQL: {e}. ")

        # Проверка Redis
        try:
            redis = get_redis_client()
            logger.info(
                f"Redis пытается подключиться к: {redis.connection_pool.connection_kwargs.get('host')}:{redis.connection_pool.connection_kwargs.get('port')}"
            )
            await redis.ping()  # type: ignore
            logger.success("Подключение к Redis установлено")
        except Exception as e:
            logger.critical(f"Ошибка подключения к Redis: {e}")
            # raise

        yield  # Здесь приложение начинает принимать запросы

        logger.info("Закрытие подключений...")
        await engine.dispose()
        await get_redis_client().close()


def setup_logging():
    logger.remove()
    # Настраиваем формат и уровень
    logger.add(
        sys.stderr,
        level=settings.log.level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    )


setup_logging()


logger.debug("Окружение перед app:{}", os.getenv("APP_CONFIG__ENV"))

app = FastAPI(
    title="Сервис доставки",
    lifespan=lifespan,
)

app.include_router(package_router)
app.include_router(debug_router)


@app.get("/", response_class=HTMLResponse)
async def read_root():
    return """
    <html>
        <head>
            <title>Сервис доставки</title>
            <style>
                body {
                    margin: 0;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    flex-direction: column;
                    font-family: sans-serif;
                    background-color: #f4f4f9;
                }
                .btn {
                    padding: 12px 24px;
                    background-color: #05998b;
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: bold;
                    transition: background 0.3s;
                }
                .btn:hover {
                    background-color: #047a6f;
                }
            </style>
        </head>
        <body>
            <h1>Сервис доставки</h1>
            <a href="/docs" class="btn">Перейти к Swagger UI (/docs)</a>
        </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
