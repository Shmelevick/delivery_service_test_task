"""
Роуты для приложения.
Pydantic модели преобразуются в чистые domain модели (датаклассы) только тут.
В остальных слоях работаем с domain моделями.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, status
from loguru import logger

from app.application.package_service import PackageService
from app.application.schemas import PackageCreate
from app.application.user_service import read_or_create_user_session
from app.domain.models import IPackage
from app.presentation.dependencies import get_package_service

router = APIRouter(prefix="/packages", tags=["Packages"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_package(
    package_data: PackageCreate,
    user_session: UUID = Depends(read_or_create_user_session),
    package_service: PackageService = Depends(get_package_service),
) -> UUID:
    logger.debug("Вход: {};\n {};\n {}\n", package_data, user_session, package_service)
    try:
        # package_data_dc = package_data.to_dataclass(IPackageCreate)
        # package_data_dc.
        package_dc = IPackage(user_session=user_session, **package_data.model_dump())
        logger.debug("Package_dc: {}", package_dc)
        return await package_service.create_package_service(package_dc)
    except Exception as e:
        # TODO add logging
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from e


@router.get("/types")
async def list_package_types(): ...


@router.get("/")
async def list_packages(): ...


# @router.get("/{package_id}")
# async def get_package_by_id(package_id: Path(...)): ...
