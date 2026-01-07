from decimal import Decimal

from httpx import AsyncClient, HTTPStatusError, RequestError
from loguru import logger
from redis.asyncio import Redis

from app.domain.repositories import ICurrencyRepository
from app.infrastructure.db import get_redis_client
from app.settings import get_settings

settings = get_settings()


class RedisCurrencyProvider(ICurrencyRepository):
    def __init__(self, redis_client: Redis):
        self.redis: Redis = redis_client
        self.cache_key = settings.redis.exchange_key
        self.cache_ttl = settings.redis.ttl

    async def get_usd_to_rub_rate(self) -> Decimal | None:

        try:
            if (cached_rate := await self.get_from_cache()) is not None:
                logger.info("Курс взят из кэша: {}", cached_rate)
                return Decimal(cached_rate)

            if (rate := await self.get_from_api()) is not None:
                await self._add_to_cache(rate)
                logger.info("Курс получен из API и закэширован")
                return Decimal(rate)
            logger.critical("Курс валюты не найден нигде!")

        except Exception as e:
            logger.exception("Ошибка: {}", e)

    async def get_from_cache(self) -> str | None:
        if cached_rate := await self.redis.get(self.cache_key):
            logger.info("Курс взят из Redis: {}", cached_rate)
            return cached_rate

    async def _add_to_cache(self, value: str) -> None:
        if result := await self.redis.set(self.cache_key, value, ex=self.cache_ttl):
            logger.debug("По ключу {} найдено значение {}", self.cache_key, result)
            return result

    async def get_from_api(self) -> str | None:
        async with AsyncClient() as client:
            try:
                logger.info("Попытка получить курс валюты...")
                response = await client.get(
                    settings.ex_api.url, timeout=settings.ex_api.timeout
                )
                response.raise_for_status()

                data = response.json()
                usd_to_rub = data["Valute"]["USD"]["Value"]
                logger.info("Курс получен: {}", usd_to_rub)

                return usd_to_rub

            except HTTPStatusError as e:
                logger.exception("Произошла ошибка HTTP: {}", e.response.status_code)
            except RequestError as e:
                logger.exception("Ошибка сети/запроса: {}", e)
            except Exception as e:
                logger.exception("Непредвиденная ошибка при обработке данных API")


async def get_redis_repo() -> RedisCurrencyProvider:
    client = get_redis_client()
    return RedisCurrencyProvider(client)
