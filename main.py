"""Точка входа FastAPI-приложения."""

import logging

from fastapi import FastAPI

from api.routes import router
from config.settings import settings

# Настраиваем логирование (INFO по умолчанию, уровень можно переопределить в .env)
logging.basicConfig(
    level=settings.log_level.upper(),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

app = FastAPI(
    title="LLM Summarization Service",
    description="Сервис суммаризации текста на базе GigaChat API",
    version="1.0.0",
)

# Подключаем роутер с эндпоинтом /summarize
app.include_router(router, tags=["summarization"])


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    """Проверка жизнеспособности сервиса."""
    return {"status": "ok", "env": settings.app_env}


@app.get("/", tags=["system"])
def root() -> dict[str, str]:
    """Корневой эндпоинт — подсказка, куда идти."""
    return {
        "service": "LLM Summarization Service",
        "docs": "/docs",
        "health": "/health",
    }