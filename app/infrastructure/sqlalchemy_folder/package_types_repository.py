from fastapi import Depends
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Annotated

from app.domain.models import IPackageType, IPackageTypeEnum
from app.domain.repositories import IPackageTypeRepository
from app.infrastructure.db import get_session
from app.infrastructure.sqlalchemy_folder.models import PackageTypeORM


class SQLAlchemyPackageTypesRepo(IPackageTypeRepository):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    def _orm_to_domain(self, orm_model: PackageTypeORM) -> IPackageType:
        logger.debug("ORM model: {}", orm_model)
        return IPackageType(id=orm_model.id, type_name=orm_model.type_name)

    async def get_all_package_types(self) -> list[IPackageType]:
        stmt = select(PackageTypeORM)
        res = await self.db_session.scalars(stmt)
        logger.debug("Res: {}", res)
        types = res.all()
        logger.debug("types: {}", types)
        return [self._orm_to_domain(t) for t in types]


async def get_sqlalchemy_package_types_repo(
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return SQLAlchemyPackageTypesRepo(session)
