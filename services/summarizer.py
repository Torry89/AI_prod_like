"""Бизнес-логика сервиса суммаризации."""

import logging
from dataclasses import dataclass

from llm.client import LLMClient
from postprocessing.cleaner import clean_summary

logger = logging.getLogger(__name__)


@dataclass
class SummarizeResult:
    """Результат работы пайплайна суммаризации."""
    summary: str
    is_fallback: bool
    word_count: int


class SummarizerService:
    """Сервис, объединяющий вызов LLM и пост-обработку."""

    def __init__(self) -> None:
        self._llm_client = LLMClient()

    async def process(self, text: str, max_words: int) -> SummarizeResult:
        """
        Основной пайплайн: принимает текст, возвращает очищенное резюме.
        """
        logger.info(f"Starting summarization pipeline (input length: {len(text)}, max_words: {max_words})")

        # 1. Вызов LLM
        llm_response = await self._llm_client.summarize(text, max_words)

        # 2. Если сработал fallback, возвращаем как есть
        if llm_response.is_fallback:
            logger.warning("Pipeline used fallback response")
            return SummarizeResult(
                summary=llm_response.content,
                is_fallback=True,
                word_count=len(llm_response.content.split())
            )

        # 3. Пост-обработка успешного ответа
        cleaned_text = clean_summary(llm_response.content, max_words)

        # Если после очистки текст пустой — возвращаем fallback
        if not cleaned_text:
            logger.error("Cleaned summary is empty, using fallback")
            fallback_msg = "Не удалось сформировать резюме. Попробуйте позже."
            return SummarizeResult(
                summary=fallback_msg,
                is_fallback=True,
                word_count=len(fallback_msg.split())
            )

        logger.info("Summarization pipeline completed successfully")
        return SummarizeResult(
            summary=cleaned_text,
            is_fallback=False,
            word_count=len(cleaned_text.split())
        )