"""
Данные pydantic схемы являются конкретной реализацией интерфейсов domain/models.
Наш фреймворк (fastapi + pydantic) зависит от абстракции (domain/models)
"""

from decimal import Decimal

from pydantic import BaseModel

from app.domain.models import IPackageTypeEnum

# Package type


class PackageType(BaseModel):
    id: int
    name: IPackageTypeEnum


# Package


class PackageCreate(BaseModel):
    name: str
    weight: float
    type: PackageType
    worth: Decimal


class PackageRead(BaseModel):
    name: str
    weight: float
    type: PackageType
    worth: Decimal
    delivery_price: Decimal | None
