from decimal import Decimal
from enum import Enum

from pydantic import BaseModel

from app.domain.models.package import PackageTypeEnum

# Package types


class PackageType(BaseModel):
    id: int
    name: PackageTypeEnum


class PackageCreate(BaseModel):
    # id: UUID
    # user_session: UUID
    name: str
    weight: float
    type_id: int
    worth: Decimal


class PackageRead(BaseModel):
    name: str
    weight: float
    type_id: int
    worth: Decimal
    delivery_price: Decimal
