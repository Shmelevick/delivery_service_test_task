"""
Данные pydantic схемы являются конкретной реализацией интерфейсов domain/models.
Наш фреймворк (fastapi + pydantic) зависит от абстракции (domain/models)
"""

from decimal import Decimal
from typing import Annotated, Literal, Type, TypeVar
from uuid import UUID, uuid4

from fastapi import Depends
from pydantic import BaseModel, Field

from app.application.user_service import read_or_create_user_session
from app.domain.models import IPackage, IPackageTypeEnum

# Package type


class PackageType(BaseModel):
    id: int
    name: IPackageTypeEnum


# Package

# T = TypeVar("T", IPackage, IPackageCreate, IPackageRead)


# class PackageBase(BaseModel):
#     def to_dataclass(
#         self,
#         domain_class: Type[T],
#     ):
#         return domain_class(**self.model_dump())


class PackageCreate(BaseModel):
    id: Annotated[UUID, Field(default_factory=uuid4)]
    name: Annotated[str, Field(min_length=1, max_length=255)]
    weight: Annotated[float, Field(gt=0, description="Вес должен быть больше 0")]
    type: Literal[1, 2, 3]
    worth: Annotated[Decimal, Field(ge=0)]


class PackageRead(BaseModel):
    name: str
    weight: float
    type: PackageType
    worth: Decimal
    delivery_price: Decimal | None
