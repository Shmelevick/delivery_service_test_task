from typing import Annotated

from fastapi import Depends

from app.application.package_service import PackageService
from app.application.package_types_service import PackageTypesService
from app.domain.repositories import IPackageRepository
from app.infrastructure.sqlalchemy_folder.package_repository import (
    get_sqlalchemy_package_repo,
)
from app.infrastructure.sqlalchemy_folder.package_types_repository import (
    get_sqlalchemy_package_types_repo,
)


def get_package_service(
    repo: Annotated[PackageService, Depends(get_sqlalchemy_package_repo)],
):
    return PackageService(repo)


def get_package_types_service(
    repo: Annotated[PackageTypesService, Depends(get_sqlalchemy_package_types_repo)],
):
    return PackageTypesService(repo)
