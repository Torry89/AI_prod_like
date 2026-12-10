"""Интеграционные тесты FastAPI-эндпоинта с замоканным сервисом."""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from main import app
from services.summarizer import SummarizeResult

client = TestClient(app)


def _mock_result(summary: str = "Краткое резюме.", is_fallback: bool = False) -> SummarizeResult:
    return SummarizeResult(
        summary=summary,
        is_fallback=is_fallback,
        word_count=len(summary.split()),
    )


def test_summarize_success() -> None:
    """Валидный запрос → 200 с резюме."""
    with patch("api.routes.summarizer_service.process", new=AsyncMock(return_value=_mock_result())):
        response = client.post(
            "/summarize",
            json={"text": "Это достаточно длинный текст для суммаризации.", "max_words": 50},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["summary"] == "Краткое резюме."
    assert body["is_fallback"] is False
    assert body["word_count"] == len(_mock_result().summary.split())


def test_summarize_returns_fallback() -> None:
    """Если сервис вернул fallback — эндпоинт отдаёт 200, но с is_fallback=true."""
    fallback = _mock_result(summary="Сервис недоступен.", is_fallback=True)
    with patch("api.routes.summarizer_service.process", new=AsyncMock(return_value=fallback)):
        response = client.post(
            "/summarize",
            json={"text": "Текст для проверки fallback-сценария.", "max_words": 50},
        )
    assert response.status_code == 200
    assert response.json()["is_fallback"] is True


def test_summarize_validation_text_too_short() -> None:
    """Текст короче 10 символов → 422."""
    response = client.post("/summarize", json={"text": "Коротко", "max_words": 50})
    assert response.status_code == 422
    assert "10" in response.text  # в сообщении упомянуто минимальное число символов


def test_summarize_validation_max_words_out_of_range() -> None:
    """max_words вне диапазона 10..500 → 422."""
    response = client.post(
        "/summarize",
        json={"text": "Достаточно длинный текст для суммаризации.", "max_words": 5},
    )
    assert response.status_code == 422


def test_summarize_validation_missing_text() -> None:
    """Если поле text отсутствует → 422."""
    response = client.post("/summarize", json={"max_words": 50})
    assert response.status_code == 422


def test_summarize_unexpected_error_returns_500() -> None:
    """Если сервис кинул неожиданное исключение — эндпоинт вернёт 500, не 200."""
    with patch(
            "api.routes.summarizer_service.process",
            new=AsyncMock(side_effect=RuntimeError("boom")),
    ):
        response = client.post(
            "/summarize",
            json={"text": "Достаточно длинный текст для суммаризации.", "max_words": 50},
        )
    assert response.status_code == 500
    assert "Внутренняя ошибка" in response.json()["detail"]


def test_health_endpoint() -> None:
    """GET /health возвращает 200 и status=ok."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"