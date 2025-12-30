from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from uuid import UUID


class PackageTypeEnum(str, Enum):
    CLOTHES = "clothes"
    ELECTRONICS = "electronics"
    OTHER = "other"


@dataclass
class PackageType:
    id: int
    type_name: Enum


@dataclass
class Package:
    id: UUID
    user_session: UUID
    name: str
    weight: float
    type: PackageType
    worth: Decimal
