import dataclasses
import uuid
from uuid import UUID, uuid4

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

    async def get_package_by_id_service(
        self, package_id: UUID
    ):  # -> IPackageRead | None:
        return await self.package_repo.get_package_by_id(package_id)
