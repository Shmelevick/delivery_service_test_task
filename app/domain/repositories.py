from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.models import IPackageTypeEnum


class IPackageRepository(ABC):
    @abstractmethod
    async def create_package(self, package_data) -> UUID:
        pass

    @abstractmethod
    async def get_packages_by_user_session(
        self, session  # TODO add sessoin
    ):  # -> list[IPackageRead]:
        """
        Возвращает список посылок пользователя со всеми полями.
        """
        pass

    @abstractmethod
    async def get_package_by_id(self, id: UUID):  # -> IPackageRead | None:
        """
        Возвращает данные о посылке по ее id.

        """
        pass


class IPackageTypeRepository(ABC):
    @abstractmethod
    async def get_package_type(self) -> IPackageTypeEnum:  # TODO проверить корректность
        """
        Возвращает все id типов посылок и сами типы.
        """
        pass
