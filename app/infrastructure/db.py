from contextlib import asynccontextmanager
from functools import partial
from typing import AsyncGenerator

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from app.settings import get_settings

settings = get_settings()


# Redis


def get_redis_client() -> Redis:
    return Redis(
        host=settings.redis.host,
        port=settings.redis.port,
        decode_responses=settings.redis.decode_responses,
    )


# Fastapi

engine = create_async_engine(
    url=str(settings.db.url),
    pool_size=settings.db.pool_size,
    max_overflow=settings.db.max_overflow,
    echo=settings.db.echo,
    echo_pool=settings.db.echo_pool,
)

session_factory = async_sessionmaker(
    bind=engine, expire_on_commit=False, autoflush=False
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# Worker

worker_engine = create_async_engine(
    url=str(settings.db.url),
    poolclass=NullPool,
)
worker_session_factory = async_sessionmaker(
    bind=worker_engine, expire_on_commit=False, autoflush=False
)


@asynccontextmanager
async def get_worker_session() -> AsyncGenerator[AsyncSession, None]:
    async with worker_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
