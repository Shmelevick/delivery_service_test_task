from fastapi import APIRouter, Depends, HTTPException
from loguru import logger

from app.application.package_service import PackageService
from app.presentation.dependencies import get_package_service

router = APIRouter(prefix="/debug", tags=["Debug"])


@router.post("/debug/run-delivery-update")
async def trigger_delivery_update(
    package_service: PackageService = Depends(get_package_service),
):
    try:
        await package_service.bulk_update_delivery_prices_service()
        return {"status": "success", "message": "Calculation triggered manually"}
    except Exception as e:
        logger.exception(f"Ошибка в ручной вставке: {e}")
        raise HTTPException(status_code=500, detail=str(e))
