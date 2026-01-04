import dataclasses
from decimal import Decimal
from uuid import UUID, uuid4

from loguru import logger

from app.application.currency_api import get_current_ex_rate
from app.domain.models import IPackageCreate, IPackageFull
from app.domain.repositories import IPackageRepository
from app.presentation.package_filters import PackageFilter
from app.presentation.pagination import Pagination


class PackageService:
    def __init__(self, package_repo: IPackageRepository):
        self.package_repo = package_repo

    async def create_package_service(self, package_data_no_id: IPackageCreate) -> UUID:
        package_id = uuid4()
        package_data_with_id = IPackageFull(
            **dataclasses.asdict(package_data_no_id), id=package_id
        )
        return await self.package_repo.create_package(package_data_with_id)

    async def get_packages_by_user_session_service(
        self,
        session: UUID,
        pagination: Pagination,
        filtration: PackageFilter,
    ):  # -> list[IPackageRead]:
        return await self.package_repo.get_packages_by_user_session(
            session, pagination, filtration
        )

    async def get_package_by_id_service(self, package_id: UUID) -> IPackageFull | None:
        return await self.package_repo.get_package_by_id(package_id)

    async def bulk_update_delivery_prices_service(self):
        if usd_to_rub := await get_current_ex_rate():
            await self.package_repo.bulk_update_delivery_prices(usd_to_rub)

    # async def count_delivery_price(self, package_id: UUID):
    #     """
    #     Считает стоимость доставки по id и записывает результат в БД
    #     """
    #     current_ex_rate = await get_current_ex_rate()
    #     if not current_ex_rate:
    #         return

    #     if package := await self.get_package_by_id_service(package_id):
    #         delivery_cost = (
    #             Decimal(package.weight) * Decimal("0.5") + package.content_price_usd * Decimal(0.01)
    #         ) * current_ex_rate

    #         logger.debug("Получили стоимость доставки: {}", delivery_cost)

    #         await self.package_repo.insert_package_delivery_cost(
    #             package_id, delivery_cost
    #         )
    #     logger.error("По указанному id нет посылок: {}", package_id)
    #     return
