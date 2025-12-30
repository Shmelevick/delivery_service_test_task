from typing import Annotated

from fastapi import Depends

from app.application.package_service import PackageService
from app.domain.repositories import IPackageRepository
from app.infrastructure.sqlalchemy_folder.package_repository import get_sqlalchemy_repo


def get_package_service(
    service: Annotated[PackageService, Depends(get_sqlalchemy_repo)],
):
    return PackageService(service)
