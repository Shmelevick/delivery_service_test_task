import asyncio
from contextlib import asynccontextmanager

from app.application.currency_api import get_current_ex_rate
from app.infrastructure.db import get_session
from app.infrastructure.sqlalchemy_folder.package_repository import (
    SQLAlchemyPackageRepo,
)
from app.worker.celery_app import app
from app.worker.worker_deps import get_repo


@app.task
def calculate_parcels_del_prices():
    async def run():
        async with get_repo(SQLAlchemyPackageRepo) as repo:
            usd_to_rub = await get_current_ex_rate()
            if usd_to_rub:
                await repo.bulk_update_delivery_prices(usd_to_rub)

    asyncio.run(run())
    # loop = asyncio.new_event_loop()
    # asyncio.set_event_loop(loop)
    # try:
    #     loop.run_until_complete(run())
    # finally:
    #     loop.close()
