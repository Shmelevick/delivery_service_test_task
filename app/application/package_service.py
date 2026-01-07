import dataclasses
from decimal import Decimal
from uuid import UUID, uuid4

from loguru import logger

from app.domain.models import IPackageCreate, IPackageFull
from app.domain.repositories import ICurrencyRepository, IPackageRepository
from app.presentation.package_filters import PackageFilter
from app.presentation.pagination import Pagination


class PackageService:
    def __init__(
        self, package_repo: IPackageRepository, currency_repo: ICurrencyRepository
    ):
        self.package_repo = package_repo
        self.currency_repo = currency_repo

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
    ) -> list[IPackageFull] | None:
        return await self.package_repo.get_packages_by_user_session(
            session, pagination, filtration
        )

    async def get_package_by_id_service(self, package_id: UUID) -> IPackageFull | None:
        return await self.package_repo.get_package_by_id(package_id)

    async def bulk_update_delivery_prices_service(
        self,
    ) -> None:
        if usd_to_rub := await self.currency_repo.get_usd_to_rub_rate():
            logger.debug("Сервис получил курс валюты: {}", usd_to_rub)
            await self.package_repo.bulk_update_delivery_prices(usd_to_rub)
            return
        logger.critical("Сервис не получил курс валюты!")
