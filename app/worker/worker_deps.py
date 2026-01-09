from contextlib import asynccontextmanager

from app.infrastructure.db import get_worker_session


@asynccontextmanager
async def get_repo(repo_class):
    """
    Универсальный помощник для воркеров.
    Сам открывает сессию для нужного репозитория.
    """
    async with get_worker_session() as session:
        yield repo_class(session)
