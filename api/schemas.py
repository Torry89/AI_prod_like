"""Pydantic-схемы для валидации запросов и ответов."""

from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):
    """Модель запроса на суммаризацию."""

    text: str = Field(
        ...,
        min_length=10,
        max_length=20000,
        description="Исходный текст для суммаризации. От 10 до 20 000 символов.",
        examples=["GigaChat — это большая языковая модель..."]
    )

    max_words: int = Field(
        default=100,
        ge=10,
        le=500,
        description="Максимальное количество слов в резюме. От 10 до 500.",
        examples=[50]
    )


class SummarizeResponse(BaseModel):
    """Модель успешного ответа сервиса."""

    summary: str = Field(..., description="Краткое резюме текста")
    is_fallback: bool = Field(..., description="True, если LLM была недоступна и сработала заглушка")
    word_count: int = Field(..., description="Количество слов в итоговом резюме")