import asyncio
from contextlib import asynccontextmanager

from loguru import logger

from app.application import package_service
from app.infrastructure.db import get_session
from app.infrastructure.redis_folder.currency_api import get_redis_repo
from app.infrastructure.sqlalchemy_folder.package_repository import (
    SQLAlchemyPackageRepo,
)
from app.presentation.dependencies import get_package_service
from app.worker.celery_app import app
from app.worker.worker_deps import get_repo


@app.task
def calculate_parcels_del_prices():
    async def run():
        async with get_repo(SQLAlchemyPackageRepo) as repo:
            package_service = get_package_service(repo, await get_redis_repo())
            await package_service.bulk_update_delivery_prices_service()
            logger.info("Celery-task calculate_parcels_del_prices закончился успешно")

    asyncio.run(run())
    # loop = asyncio.new_event_loop()
    # asyncio.set_event_loop(loop)
    # try:
    #     loop.run_until_complete(run())
    # finally:
    #     loop.close()
