import dataclasses
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from loguru import logger
from sqlalchemy import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.models import IPackage
from app.domain.repositories import IPackageRepository
from app.infrastructure.db import get_session
from app.infrastructure.sqlalchemy_folder.models import PackageORM


class SQLAlchemyPackageRepo(IPackageRepository):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def create_package(self, package_data: IPackage) -> UUID | None:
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
        self, session  # TODO add sessoin
    ):  # -> list[IPackageRead]:
        """
        Возвращает список посылок пользователя со всеми полями.
        """
        pass

    async def get_package_by_id(self, id: UUID):  # -> IPackageRead | None:
        """
        Возвращает данные о посылке по ее id.

        """
        pass


async def get_sqlalchemy_repo(session: Annotated[AsyncSession, Depends(get_session)]):
    return SQLAlchemyPackageRepo(session)
