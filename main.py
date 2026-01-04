import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.presentation.routers.debug import router as debug_router
from app.presentation.routers.routers import router as package_router

app = FastAPI(title="Сервис доставки")

app.include_router(package_router)
app.include_router(debug_router)


@app.get("/", response_class=HTMLResponse)
async def read_root():
    return """
    <html>
        <head>
            <title>Сервис доставки</title>
            <style>
                body {
                    margin: 0;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    flex-direction: column;
                    font-family: sans-serif;
                    background-color: #f4f4f9;
                }
                .btn {
                    padding: 12px 24px;
                    background-color: #05998b;
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: bold;
                    transition: background 0.3s;
                }
                .btn:hover {
                    background-color: #047a6f;
                }
            </style>
        </head>
        <body>
            <h1>Сервис доставки</h1>
            <a href="/docs" class="btn">Перейти к Swagger UI (/docs)</a>
        </body>
    </html>
    """


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
