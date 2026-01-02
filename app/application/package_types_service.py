from app.domain.models import IPackageType
from app.domain.repositories import IPackageTypeRepository


class PackageTypesService:
    def __init__(self, package_types_repo: IPackageTypeRepository):
        self.package_types_repo = package_types_repo

    async def get_all_package_types_service(self) -> list[IPackageType]:
        return await self.package_types_repo.get_all_package_types()
