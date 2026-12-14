from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.db import init_db
from app.routes import router

# Строим путь к HTML-странице от папки, где лежит main.py.
INDEX_PATH = Path(__file__).resolve().parent / "static" / "index.html"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Код до yield выполняется при запуске. Создаём таблицу, если её ещё нет.
    init_db()
    yield


# Создаём приложение и подключаем маршруты погоды и поездок.
app = FastAPI(title="Weather & Trip Planner", lifespan=lifespan)
app.include_router(router)


# Главная страница отдаёт HTML. В Swagger этот маршрут скрыт.
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(INDEX_PATH, media_type="text/html")