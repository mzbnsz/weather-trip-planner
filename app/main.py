from contextlib import asynccontextmanager
from fastapi import FastAPI
from pathlib import Path
from fastapi.responses import FileResponse
from app.db import init_db
from app.routes import router

INDEX_PATH = Path(__file__).resolve().parent / "static" / "index.html"

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Weather & Trip Planner", lifespan=lifespan)
app.include_router(router)

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(INDEX_PATH, media_type="text/html")