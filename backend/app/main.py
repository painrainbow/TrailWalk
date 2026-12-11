"""
Точка входа FastAPI.

На этом этапе подключаем только /health и (позже) роутеры.
Роутеры characters/logs/map подключим, когда создадим их файлы.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings


from app.routers import auth, characters, logs, map as map_router

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Здесь позже можно проверять подключение к БД, прогревать кэши и т.п.
    yield


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

# CORS: на dev-этапе разрешаем всё (фронтенд Vite на другом порту).
# В проде сузить до конкретного origin.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["service"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


# --- Роутеры (подключим позже) ---
# from app.routers import auth, characters, logs, map as map_router
app.include_router(characters.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(map_router.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
