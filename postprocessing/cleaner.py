"""Модуль пост-обработки ответов LLM."""

import logging
import re

logger = logging.getLogger(__name__)

# Паттерны для очистки
_PREAMBLE_PATTERN = re.compile(
    r"^(Вот|Конечно|Ниже|Я подготовил|Вот краткое|Вот ваше).*?:\s*",
    re.IGNORECASE
)
_MARKDOWN_PATTERN = re.compile(r"(\*\*|__|##|###|\*|_)")
_MULTIPLE_SPACES = re.compile(r"\s+")

def clean_summary(raw_text: str, max_words: int) -> str:
    """
    Очищает ответ модели: убирает Markdown, преамбулы и лишние пробелы.
    При необходимости обрезает по границам предложений.
    """
    if not raw_text or not raw_text.strip():
        logger.warning("LLM returned empty or whitespace-only response")
        return ""

    text = raw_text.strip()

    # 1. Убираем типичные преамбулы в начале
    text = _PREAMBLE_PATTERN.sub("", text).strip()

    # 2. Убираем Markdown-разметку
    text = _MARKDOWN_PATTERN.sub("", text)

    # 3. Убираем лишние пробелы и переносы строк
    text = _MULTIPLE_SPACES.sub(" ", text).strip()

    # 4. Проверяем лимит слов и мягко обрезаем
    words = text.split()
    if len(words) > max_words:
        logger.info(f"Summary exceeds {max_words} words, truncating...")
        # Разбиваем на предложения, чтобы не обрубать на полуслове
        sentences = re.split(r"(?<=[.!?])\s+", text)
        truncated_text = ""
        for sentence in sentences:
            if len(truncated_text.split()) + len(sentence.split()) <= max_words:
                truncated_text += sentence + " "
            else:
                break
        # Если даже первое предложение слишком длинное, обрубаем по словам
        if not truncated_text.strip():
            truncated_text = " ".join(words[:max_words]) + "..."
        text = truncated_text.strip()

    return text