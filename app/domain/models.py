from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from uuid import UUID


class IPackageTypeEnum(str, Enum):
    CLOTHES = "clothes"
    ELECTRONICS = "electronics"
    OTHER = "other"


@dataclass
class IPackageType:
    id: int
    type_name: Enum


# Package


@dataclass
class IPackage:
    """Все данные о посылке"""

    id: UUID
    user_session: UUID
    name: str
    weight: float
    type: IPackageType
    worth: Decimal
    delivery_price: Decimal | None = None


# @dataclass
# class IPackageCreate:
#     name: str
#     weight: float
#     type: IPackageType
#     worth: Decimal


# @dataclass
# class IPackageRead:
#     # id: UUID
#     # user_session: UUID
#     name: str
#     weight: float
#     type: IPackageType
#     worth: Decimal
#     delivery_price: Decimal | None
