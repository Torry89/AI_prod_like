"""HTTP-эндпоинты сервиса."""

import logging

from fastapi import APIRouter, HTTPException

from api.schemas import SummarizeRequest, SummarizeResponse
from services.summarizer import SummarizerService

logger = logging.getLogger(__name__)
router = APIRouter()

# Создаем экземпляр сервиса один раз при старте
summarizer_service = SummarizerService()


@router.post(
    "/summarize",
    response_model=SummarizeResponse,
    status_code=200,
    summary="Суммаризация текста",
    description="Принимает текст и возвращает его краткое резюме.",
)
async def summarize(request: SummarizeRequest) -> SummarizeResponse:
    """
    Эндпоинт суммаризации.

    Автоматическая валидация:
    - Если text < 10 символов → 422 Unprocessable Entity
    - Если max_words < 10 или > 500 → 422 Unprocessable Entity
    """
    logger.info(f"Received /summarize request: text_len={len(request.text)}, max_words={request.max_words}")

    try:
        # Вызываем бизнес-логику
        result = await summarizer_service.process(request.text, request.max_words)

        # Возвращаем результат (даже если is_fallback=True — это успешный ответ)
        return SummarizeResponse(
            summary=result.summary,
            is_fallback=result.is_fallback,
            word_count=result.word_count,
        )
    except Exception as e:
        # Если что-то пошло не так на уровне сервиса (не LLM), возвращаем 500
        logger.exception("Unexpected error in /summarize endpoint")
        raise HTTPException(
            status_code=500,
            detail="Внутренняя ошибка сервера. Пожалуйста, попробуйте позже."
        ) from e