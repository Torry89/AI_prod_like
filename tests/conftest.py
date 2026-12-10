"""Общие pytest-фикстуры для всех тестов."""

import pytest

from llm.client import LLMResponse


@pytest.fixture
def fake_llm_success() -> FakeLLMClient:
    """Фейковый LLM-клиент, который возвращает успешный ответ."""
    return FakeLLMClient(
        response=LLMResponse(
            content="GigaChat — это языковая модель от Сбера.",
            is_fallback=False,
        )
    )


@pytest.fixture
def fake_llm_fallback() -> FakeLLMClient:
    """Фейковый LLM-клиент, который возвращает fallback."""
    return FakeLLMClient(
        response=LLMResponse(
            content="Сервис временно недоступен.",
            is_fallback=True,
        )
    )


class FakeLLMClient:
    """Простая замена настоящему LLMClient для тестов.

    Не делает сетевых запросов — просто возвращает заранее заданный ответ.
    Совместим по интерфейсу с настоящим LLMClient: метод summarize(...)
    принимает те же аргументы и возвращает LLMResponse.
    """

    def __init__(self, response: LLMResponse) -> None:
        self._response = response
        self.calls: list[tuple[str, int]] = []  # для проверки аргументов

    async def summarize(self, text: str, max_words: int) -> LLMResponse:
        self.calls.append((text, max_words))
        return self._response