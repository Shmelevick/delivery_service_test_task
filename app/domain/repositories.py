from abc import ABC, abstractmethod
from decimal import Decimal
from uuid import UUID

from app.domain.models import IPackageType


class IPackageRepository(ABC):
    @abstractmethod
    async def create_package(self, package_data) -> UUID:
        pass

    @abstractmethod
    async def get_packages_by_user_session(
        self, *args, **kwargs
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

    # @abstractmethod
    # async def count_delivery_price_by_id(self, id: UUID):
    #     """
    #     Считает стоимость доставки посылки по ее ID

    #     """
    #     pass

    # @abstractmethod
    # async def insert_package_delivery_cost(
    #     self, package_id: UUID, delivery_cost: Decimal
    # ):
    #     """
    #     Добавляет в таблицу стоимость доставки
    #     """
    #     pass

    @abstractmethod
    async def bulk_update_delivery_prices(self, usd_to_rub: Decimal):
        """
        Добавляет в таблицу стоимость доставки
        """
        pass


class IPackageTypeRepository(ABC):
    @abstractmethod
    async def get_all_package_types(
        self,
    ) -> list[IPackageType]:  # TODO проверить корректность
        """
        Возвращает все id типов посылок и сами типы.
        """
        pass
