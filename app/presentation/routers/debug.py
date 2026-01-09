from fastapi import APIRouter, Depends, HTTPException
from loguru import logger
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.package_service import PackageService
from app.infrastructure.db import get_session
from app.presentation.dependencies import get_package_service

router = APIRouter(prefix="/debug", tags=["Debug"])


@router.post("/run-delivery-update")
async def trigger_delivery_update(
    package_service: PackageService = Depends(get_package_service),
):
    """
    Для отладки: вычисляет стоимость всех доставок и заносит в БД
    """
    try:
        await package_service.bulk_update_delivery_prices_service()
        return {"status": "success", "message": "Calculation triggered manually"}
    except Exception as e:
        logger.exception(f"Ошибка в ручной вставке: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/db-name")
async def get_db_name(session: AsyncSession = Depends(get_session)):
    """
    Тест: возвращает имя БД
    """

    result = await session.execute(text("SELECT current_database()"))
    res = result.scalar()
    print("^%&675657", res)
    return {"name": res}
