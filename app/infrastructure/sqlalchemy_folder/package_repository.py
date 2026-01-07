import dataclasses
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from loguru import logger
from sqlalchemy import insert, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.domain.models import IPackageFull, IPackageType
from app.domain.repositories import IPackageRepository
from app.infrastructure.db import get_session
from app.infrastructure.sqlalchemy_folder.models import PackageORM
from app.presentation.package_filters import PackageFilter
from app.presentation.pagination import Pagination


class SQLAlchemyPackageRepo(IPackageRepository):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    def _orm_to_domain(self, orm_model: PackageORM) -> IPackageFull:
        logger.debug("ORM model: {}", orm_model)
        return IPackageFull(
            id=orm_model.id,
            user_session=orm_model.user_session,
            name=orm_model.name,
            weight=orm_model.weight,
            type=IPackageType(
                orm_model.package_type.id, orm_model.package_type.type_name
            ),
            content_price_usd=orm_model.content_price_usd,
            delivery_price_rub=orm_model.delivery_price_rub,
        )

    def _domain_to_orm(self, domain_model: IPackageFull):
        """Currently not needed"""
        ...

    async def create_package(self, package_data: IPackageFull) -> UUID | None:
        """
        Добавляет посылку в БД.
        Выполняется в рамках сессии пользователя.
        """

        stmt = insert(PackageORM).values(dataclasses.asdict(package_data))
        logger.debug("stmt: {}; {}", stmt, dataclasses.asdict(package_data))
        await self.db_session.execute(stmt)
        await self.db_session.commit()
        logger.debug("Опа!{}", package_data)
        return package_data.id

    async def get_packages_by_user_session(
        self,
        user_session: UUID,
        pagination: Pagination,
        filtration: PackageFilter,
    ):  # -> list[PackageRead] | None:
        """
        Возвращает список посылок пользователя со всеми полями.
        """
        stmt = (
            select(PackageORM)
            .options(joinedload(PackageORM.package_type))
            .where(PackageORM.user_session == user_session)
        )

        # Add filters:
        # Filter by whether delivery is calculated
        if filtration.filter_by_calc_delivery is not None:
            if filtration.filter_by_calc_delivery:
                stmt = stmt.where(PackageORM.delivery_price_rub.is_not(None))
            else:
                stmt = stmt.where(PackageORM.delivery_price_rub.is_(None))

        # Filter by type
        if filtration.filter_by_type is not None:
            stmt = stmt.where(PackageORM.type == filtration.filter_by_type)

        # Pagination
        stmt = stmt.limit(pagination.limit).offset(pagination.offset)
        logger.debug("stmt: {}", stmt)

        result = await self.db_session.scalars(stmt)
        orm_packages = result.all()

        logger.debug("orm_packages: {}", orm_packages)
        return [self._orm_to_domain(p) for p in orm_packages]

    async def get_package_by_id(self, package_id: UUID):  # -> IPackageRead | None:
        """
        Возвращает данные о посылке по ее id.

        """
        stmt = (
            select(PackageORM)
            .options(joinedload(PackageORM.package_type))
            .where(PackageORM.id == package_id)
        )
        logger.info("stmt: {}", stmt)
        package = await self.db_session.scalar(stmt)
        logger.info("package: {}", package)
        return self._orm_to_domain(package) if package is not None else None

    # async def insert_package_delivery_cost(
    #     self, package_id: UUID, delivery_cost: Decimal
    # ):
    #     """
    #     Добавляет в таблицу стоимость доставки
    #     """
    #     stmt = (
    #         update(PackageORM)
    #         .where(PackageORM.id == package_id)
    #         .values(delivery_price_rub=delivery_cost)
    #         .returning(PackageORM)
    #     )
    #     # TODO

    async def bulk_update_delivery_prices(self, usd_to_rub: Decimal):
        stmt = (
            update(PackageORM)
            .where(PackageORM.delivery_price_rub == None)
            .values(
                delivery_price_rub=(
                    (PackageORM.weight * 0.5 + PackageORM.content_price_usd * 0.01)
                    * usd_to_rub
                )
            )
        )

        result = await self.db_session.execute(stmt)
        await self.db_session.commit()
        count = result.rowcount  # type: ignore
        logger.info("Добавили стоимость доставки {} посылкам", count)


async def get_sqlalchemy_package_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return SQLAlchemyPackageRepo(session)
