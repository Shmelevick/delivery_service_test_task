from decimal import Decimal

from httpx import AsyncClient, HTTPStatusError, RequestError
from loguru import logger

from app.settings import settings


async def get_current_ex_rate() -> Decimal | None:
    async with AsyncClient() as client:
        try:
            logger.info("Попытка получить курс валюты...")
            response = await client.get(settings.ex_api.url, timeout=10.0)
            response.raise_for_status()

            data = response.json()
            usd_to_rub = data["Valute"]["USD"]["Value"]
            logger.info("Курс получен: {}", usd_to_rub)

            return Decimal(usd_to_rub)

        except HTTPStatusError as e:
            logger.exception("Произошла ошибка HTTP: {}", e.response.status_code)
        except RequestError as e:
            logger.exception("Ошибка сети/запроса: {}", e)
        except Exception as e:
            # Это поймает AttributeError, KeyError и прочие ошибки логики
            logger.exception("Непредвиденная ошибка при обработке данных API")
