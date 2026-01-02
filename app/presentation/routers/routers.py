"""
Роуты для приложения.
Pydantic модели преобразуются в чистые domain модели (датаклассы) только тут.
В остальных слоях работаем с domain моделями.
"""

from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from loguru import logger

from app.application.package_service import PackageService
from app.application.schemas import PackageCreate, PackageRead
from app.application.user_service import (
    get_or_create_session_id,
    get_session_id_or_none,
)
from app.domain.models import IPackageCreate
from app.presentation.dependencies import get_package_service
from app.presentation.package_filters import FilterDep
from app.presentation.pagination import Pagination, PaginationDep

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
    logger.debug("Вход: {};\n {};\n {}\n", package_data, user_session, package_service)
    try:
        package_dc = IPackageCreate(
            user_session=user_session, **package_data.model_dump()
        )
        logger.debug("Package_dc: {}", package_dc)
        return await package_service.create_package_service(package_dc)
    except Exception as e:
        logger.exception("Неопознанная ошибка: {}", e)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from e


@router.get("/")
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
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return await package_service.get_packages_by_user_session_service(
        user_session, pagination, filtration
    )


@router.get("/{package_id}")
async def get_package_by_id(
    package_id: Annotated[UUID, Path(..., description="ID посылки в формате UUID")],
    package_service: PackageService = Depends(get_package_service),
):
    return await package_service.get_package_by_id_service(package_id)


@router.get("/types")
async def list_package_types(a: Literal[1, 2, 3]): ...
