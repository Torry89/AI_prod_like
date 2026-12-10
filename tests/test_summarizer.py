"""Тесты пайплайна суммаризации (без реального LLM)."""

import pytest

from llm.client import LLMResponse
from services.summarizer import SummarizerService
from tests.conftest import FakeLLMClient


@pytest.mark.asyncio
async def test_pipeline_success(fake_llm_success: FakeLLMClient) -> None:
    """Успешный пайплайн: LLM ответил, cleaner очистил, флаг fallback=False."""
    service = SummarizerService()
    service._llm_client = fake_llm_success  # подменяем клиент

    result = await service.process(
        text="GigaChat — это большая языковая модель от Сбера.",
        max_words=50,
    )

    assert result.is_fallback is False
    assert "GigaChat" in result.summary
    assert result.word_count > 0
    # Проверяем, что в LLM действительно передали исходный текст
    assert fake_llm_success.calls == [("GigaChat — это большая языковая модель от Сбера.", 50)]


@pytest.mark.asyncio
async def test_pipeline_fallback_passthrough(fake_llm_fallback: FakeLLMClient) -> None:
    """Если LLM вернула fallback — сервис прокидывает его без очистки."""
    service = SummarizerService()
    service._llm_client = fake_llm_fallback

    result = await service.process(text="Какой-то текст для суммаризации.", max_words=50)

    assert result.is_fallback is True
    assert result.summary == "Сервис временно недоступен."


@pytest.mark.asyncio
async def test_pipeline_empty_llm_response() -> None:
    """Если LLM вернула пустую строку — сервис сам подставит fallback."""
    service = SummarizerService()
    service._llm_client = FakeLLMClient(
        response=LLMResponse(content="", is_fallback=False)
    )

    result = await service.process(text="Текст запроса для суммаризации.", max_words=50)

    assert result.is_fallback is True
    assert result.summary  # fallback-сообщение не пустое