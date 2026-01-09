"""
Роуты для приложения.
Pydantic модели преобразуются в чистые domain модели (датаклассы) только тут.
В остальных слоях работаем с domain моделями.
"""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, status
from loguru import logger

from app.application.package_service import PackageService
from app.application.package_types_service import PackageTypesService
from app.application.schemas import PackageCreate, PackageRead, PackageType
from app.application.user_service import (
    get_or_create_session_id,
    get_session_id_or_none,
)
from app.domain.models import IPackageCreate
from app.presentation.dependencies import get_package_service, get_package_types_service
from app.presentation.package_filters import FilterDep
from app.presentation.pagination import PaginationDep

router = APIRouter(prefix="/packages", tags=["Packages"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_package(
    package_data: PackageCreate,
    user_session: UUID = Depends(get_or_create_session_id),
    package_service: PackageService = Depends(get_package_service),
) -> UUID:
    """
    Возвращает id посылки
    """
    logger.debug(
        "Входные данные: {};\n {};\n {}\n", package_data, user_session, package_service
    )

    try:
        package_dc = IPackageCreate(
            user_session=user_session, **package_data.model_dump()
        )
        logger.debug("Package_dc: {}", package_dc)
        return await package_service.create_package_service(package_dc)
    except Exception as e:
        logger.exception("Неопознанная ошибка: {}", e)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from e


@router.get(
    "/", response_model=list[PackageRead] | None, status_code=status.HTTP_200_OK
)
async def list_packages(
    pagination: PaginationDep,
    filtration: FilterDep,
    user_session: UUID = Depends(get_session_id_or_none),
    package_service: PackageService = Depends(get_package_service),
) -> list[PackageRead] | None:
    """
    Можно добавить сортировку
    """
    if user_session is None:
        logger.info("Неудачная попытка получить данные о посылках по сессии!")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    if (
        result := await package_service.get_packages_by_user_session_service(
            user_session, pagination, filtration
        )
    ) is not None:
        logger.info("Выданы данные о {} посылках по сессии!", len(result))
        return [PackageRead.model_validate(r) for r in result]


@router.get("/types", response_model=list[PackageType], status_code=status.HTTP_200_OK)
async def list_package_types(
    package_types_service: PackageTypesService = Depends(get_package_types_service),
):
    if (
        result := await package_types_service.get_all_package_types_service()
    ) is not None:
        logger.info("Выданы данные о типах посылок!")
        return result


@router.get("/{package_id}", response_model=PackageRead, status_code=status.HTTP_200_OK)
async def get_package_by_id(
    package_id: Annotated[UUID, Path(..., description="ID посылки в формате UUID")],
    package_service: PackageService = Depends(get_package_service),
):
    if package := await package_service.get_package_by_id_service(package_id):
        logger.info("Выданы данные посылки по ID!")
        return package
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
