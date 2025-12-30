from decimal import Decimal
from uuid import UUID

from sqlalchemy import Float, ForeignKey, Numeric
from sqlalchemy.dialects.postgresql import ENUM as PGEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship

from app.domain.models import IPackageTypeEnum

Base = declarative_base()


class PackageORM(Base):
    __tablename__ = "packages"

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True)
    user_session: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    type: Mapped[int] = mapped_column(ForeignKey("package_types.id"), nullable=False)
    worth: Mapped[Decimal] = mapped_column(
        Numeric(precision=10, scale=2), nullable=False
    )
    delivery_price: Mapped[Decimal] = mapped_column(
        Numeric(precision=10, scale=2), nullable=True
    )

    package_type: Mapped["PackageTypeORM"] = relationship(
        "PackageTypeORM", back_populates="package"
    )


class PackageTypeORM(Base):
    __tablename__ = "package_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    type_name: Mapped[IPackageTypeEnum] = mapped_column(
        PGEnum(IPackageTypeEnum, name="package_type_enum"), nullable=False, unique=True
    )

    package: Mapped["PackageORM"] = relationship(
        "PackageORM", back_populates="package_type"
    )
