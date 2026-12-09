"""Асинхронный клиент для взаимодействия с GigaChat API."""


import logging
from dataclasses import dataclass

from gigachat import GigaChat
from gigachat.models import ChatCompletionRequest, ChatMessage
from gigachat.exceptions import (
    AuthenticationError,
    BadRequestError,
    ForbiddenError,
    GigaChatException,
    NotFoundError,
    RateLimitError,
    RequestEntityTooLargeError,
    ServerError,
    UnprocessableEntityError,
)

from config.settings import settings
from llm.prompts import build_summarize_messages

logger = logging.getLogger(__name__)

@dataclass
class LLMResponse:
    """Результат вызова LLM, включая флаг fallback."""
    content: str
    is_fallback: bool = False


class LLMClient:
    """
    Обёртка над GigaChat SDK с обработкой ошибок, ретраями и fallback.
    """

    def __init__(self) -> None:
        """Инициализирует клиент GigaChat с настройками из конфигурации."""
        self._client = GigaChat(
            credentials=settings.gigachat_credentials,
            model=settings.gigachat_model,
            timeout=settings.gigachat_timeout,
            # Включаем встроенные ретраи для временных ошибок (429, 5xx)
            max_retries=settings.gigachat_max_retries,
            retry_on_status_codes=(429, 500, 502, 503, 504),
            verify_ssl_certs=False,
        )
        logger.info("LLM client initialized for model '%s'", settings.gigachat_model)

    async def summarize(self, text: str, max_words: int) -> LLMResponse:
        """
        Отправляет запрос на суммаризацию в GigaChat.

        При любой ошибке (сеть, аутентификация, сервер) возвращает
        fallback-ответ, чтобы сервис оставался отказоустойчивым.

        Args:
            text: Исходный текст.
            max_words: Максимальное количество слов в резюме.

        Returns:
            LLMResponse с результатом или fallback-сообщением.
        """


        messages = build_summarize_messages(text, max_words)
        logger.info("Sending request to GigaChat (text length: %d, max_words: %d)", len(text), max_words)

        try:
            chat_messages = [ChatMessage(role=m["role"], content=m["content"]) for m in messages]
            request = ChatCompletionRequest(messages=chat_messages)
            response = await self._client.achat.create(request)
            content = response.messages[0].content[0].text
            logger.info("GigaChat response received successfully")
            return LLMResponse(content=content, is_fallback=False)

        except AuthenticationError as e:
            logger.error("GigaChat authentication failed: %s", e)
        except RateLimitError as e:
            logger.error("GigaChat rate limit exceeded, retry after %s seconds: %s", e.retry_after, e)
        except (BadRequestError, UnprocessableEntityError) as e:
            logger.error("GigaChat rejected the request: %s", e)
        except (ForbiddenError, NotFoundError) as e:
            logger.error("GigaChat access or resource error: %s", e)
        except RequestEntityTooLargeError as e:
            logger.error("GigaChat request payload too large: %s", e)
        except ServerError as e:
            logger.error("GigaChat server error: %s", e)
        except GigaChatException as e:
            logger.error("GigaChat client error: %s", e)
        except Exception as e:
            logger.exception("Unexpected error during GigaChat call: %s", e)

        # Любая из ошибок выше приводит к fallback-ответу
        fallback_text = (
            "Извините, сервис суммаризации временно недоступен. "
            "Пожалуйста, попробуйте позже."
        )
        return LLMResponse(content=fallback_text, is_fallback=True)