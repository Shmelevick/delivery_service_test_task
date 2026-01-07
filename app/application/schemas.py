"""
Данные pydantic схемы являются конкретной реализацией интерфейсов domain/models.
Наш фреймворк (fastapi + pydantic) зависит от абстракции (domain/models)
"""

from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, AliasPath, BaseModel, ConfigDict, Field

from app.domain.models import IPackageTypeEnum

# Package type


class PackageType(BaseModel):
    id: int
    type_name: IPackageTypeEnum


# Package


class PackageBase(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=255, examples=["Наушники"])]
    weight: Annotated[
        float,
        Field(gt=0, description="Вес должен быть больше 0", examples=[150.32]),
        AfterValidator(lambda x: round(x, 2)),
    ]
    type: PackageType
    content_price_usd: Annotated[
        Decimal,
        Field(ge=0, examples=["98.32"]),
        AfterValidator(lambda x: round(x, 2)),
    ]


class PackageCreate(PackageBase):
    type: int = Field(..., description="ID типа (1, 2 или 3)", examples=[1])


class PackageRead(PackageBase):
    id: UUID
    delivery_price_rub: Annotated[
        Decimal | str | None,
        Field(ge=0, examples=["12.54"]),
        AfterValidator(lambda x: round(x, 2) if x is not None else "Не рассчитано"),
    ]
    model_config = ConfigDict(from_attributes=True)
    type: Annotated[
        IPackageTypeEnum, Field(validation_alias=AliasPath("type", "type_name"))
    ]
