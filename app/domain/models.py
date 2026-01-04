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


# Abstract
@dataclass
class IPackageBase:
    """Все данные о посылке"""

    user_session: UUID
    name: str
    weight: float
    type: IPackageType
    content_price_usd: Decimal


# Used


@dataclass
class IPackageCreate(IPackageBase): ...


@dataclass
class IPackageFull(IPackageBase):
    id: UUID
    delivery_price_rub: Decimal | None = None


# @dataclass
# class IPackageRead:
#     # id: UUID
#     # user_session: UUID
#     name: str
#     weight: float
#     type: IPackageType
#     content_price_usd: Decimal
#     delivery_price_rub: Decimal | None
