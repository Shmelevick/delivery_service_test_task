"""
Данные pydantic схемы являются конкретной реализацией интерфейсов domain/models.
Наш фреймворк (fastapi + pydantic) зависит от абстракции (domain/models)
"""

from decimal import Decimal
from typing import Annotated, Literal, Type, TypeVar
from uuid import UUID, uuid4

from fastapi import Depends
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.domain.models import IPackageTypeEnum

# Package type


class PackageType(BaseModel):
    id: int
    type_name: IPackageTypeEnum


# Package

# T = TypeVar("T", IPackage, IPackageCreate, IPackageRead)


# class PackageBase(BaseModel):
#     def to_dataclass(
#         self,
#         domain_class: Type[T],
#     ):
#         return domain_class(**self.model_dump())
class PackageBase(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=255, examples=["Наушники"])]
    weight: Annotated[
        float,
        Field(gt=0, description="Вес должен быть больше 0", examples=[150.32]),
        AfterValidator(lambda x: round(x, 2)),
    ]
    type: Literal[1, 2, 3]
    worth: Annotated[
        Decimal,
        Field(ge=0, examples=["98.32"]),
        AfterValidator(lambda x: round(x, 2)),
    ]


class PackageCreate(PackageBase):
    pass


class PackageRead(PackageBase):
    id: UUID
    delivery_price: Annotated[
        Decimal | None,
        Field(ge=0, examples=["12.54"]),
        AfterValidator(lambda x: round(x, 2) if x is not None else x),
    ]
    model_config = ConfigDict(from_attributes=True)
