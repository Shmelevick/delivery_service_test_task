import uvicorn
from fastapi import FastAPI

from app.presentation.routers.routers import router as package_router

app = FastAPI(title="Сервис доставки")

app.include_router(package_router)


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
