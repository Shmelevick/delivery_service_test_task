from typing import Annotated

from fastapi import Depends

from app.application.package_service import PackageService
from app.application.package_types_service import PackageTypesService
from app.domain.repositories import IPackageRepository, IPackageTypeRepository
from app.infrastructure.redis_folder.currency_api import (
    RedisCurrencyProvider,
    get_redis_repo,
)
from app.infrastructure.sqlalchemy_folder.package_repository import (
    get_sqlalchemy_package_repo,
)
from app.infrastructure.sqlalchemy_folder.package_types_repository import (
    get_sqlalchemy_package_types_repo,
)


def get_package_service(
    package_repo: Annotated[IPackageRepository, Depends(get_sqlalchemy_package_repo)],
    redis_repo: Annotated[RedisCurrencyProvider, Depends(get_redis_repo)],
):
    return PackageService(package_repo, redis_repo)


def get_package_types_service(
    package_repo: Annotated[
        IPackageTypeRepository, Depends(get_sqlalchemy_package_types_repo)
    ],
):
    return PackageTypesService(package_repo)
