from uuid import UUID, uuid4

from app.domain.models import IPackage
from app.domain.repositories import IPackageRepository


class PackageService:
    def __init__(self, package_repo: IPackageRepository):
        self.package_repo = package_repo

    # @staticmethod
    # def _create_package_uuid() -> UUID:
    #   return uuid4()

    async def create_package_service(self, package_data: IPackage) -> UUID:
        return await self.package_repo.create_package(package_data)

    async def get_packages_by_user_session_service(
        self, session: UUID
    ):  # -> list[IPackageRead]:  # TODO session
        return await self.package_repo.get_packages_by_user_session(session)

    async def get_package_by_id_service(self, id: UUID):  # -> IPackageRead | None:
        return await self.package_repo.get_package_by_id(id)
