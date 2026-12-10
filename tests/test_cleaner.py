"""Юнит-тесты пост-обработки ответов модели."""

import pytest

from postprocessing.cleaner import clean_summary


def test_clean_removes_markdown() -> None:
    """Markdown-разметка (**жирный**, ## заголовки) должна удаляться."""
    raw = "## Главное\n\n**GigaChat** — это _модель_ от Сбера."
    result = clean_summary(raw, max_words=100)
    assert "**" not in result
    assert "##" not in result
    assert "_" not in result
    assert "GigaChat" in result


def test_clean_removes_preamble() -> None:
    """Типичные преамбулы модели («Вот резюме:») должны удаляться."""
    raw = "Вот краткое резюме: GigaChat — это модель от Сбера."
    result = clean_summary(raw, max_words=100)
    assert not result.lower().startswith("вот")
    assert result.startswith("GigaChat")


def test_clean_normalizes_whitespace() -> None:
    """Множественные пробелы и переносы строк должны схлопываться."""
    raw = "Первое    предложение.\n\nВторое\t\tпредложение."
    result = clean_summary(raw, max_words=100)
    assert "  " not in result
    assert "\n" not in result
    assert result == "Первое предложение. Второе предложение."


def test_clean_truncates_by_sentences() -> None:
    """Если слов больше max_words, обрезаем по границам предложений."""
    raw = "Первое короткое. Второе короткое. Третье короткое предложение, которое не влезет."
    result = clean_summary(raw, max_words=5)
    # Должно остаться ровно столько, сколько помещается, но на границе предложения
    assert len(result.split()) <= 5
    assert result.endswith(".")


def test_clean_truncates_single_long_sentence() -> None:
    """Если одно предложение длиннее max_words — рубим по словам с многоточием."""
    raw = " ".join(["слово"] * 20) + "."
    result = clean_summary(raw, max_words=5)
    words = result.replace("...", "").split()
    assert len(words) == 5
    assert result.endswith("...")


@pytest.mark.parametrize("raw", ["", "   ", "\n\n\n", None])
def test_clean_returns_empty_for_blank(raw: str | None) -> None:
    """Пустой / пробельный / None вход → пустая строка."""
    assert clean_summary(raw or "", max_words=100) == ""