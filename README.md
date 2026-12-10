# LLM Summarization Service

Сервис суммаризации текста на базе GigaChat API. Принимает текст, отправляет его в LLM, очищает ответ от артефактов и возвращает краткое резюме.

**🔗 Ссылка на Pull Request:** [https://github.com/Torry89/AI_prod_like/pull/1](https://github.com/Torry89/AI_prod_like/pull/1)


## 🏗 Архитектура

Проект разделен на слои для обеспечения тестируемости и изоляции логики:

``` text
├── api/                  # HTTP-слой (FastAPI-роутеры, Pydantic-схемы)
├── services/             # Бизнес-логика (пайплайн обработки запроса)
├── llm/                  # Модуль LLM (обертка над GigaChat SDK, промпты)
├── postprocessing/       # Пост-обработка (очистка Markdown, удаление преамбул)
├── config/               # Конфигурация (настройки через .env)
├── tests/                # Юнит- и интеграционные тесты (pytest)
├── .github/workflows/    # CI-пайплайн (GitHub Actions)
├── main.py               # Точка входа FastAPI-приложения
├── requirements.txt      # Зависимости проекта
└── pytest.ini            # Конфигурация тестов
```
Ключевые компоненты:

- API-слой (api/) — FastAPI, эндпоинт POST /summarize, валидация входных данных через Pydantic.

- Бизнес-логика (services/) — пайплайн: вызов LLM → пост-обработка → формирование ответа.

- LLM-модуль (llm/) — асинхронная обертка над GigaChat SDK, таймауты, ретраи, обработка сетевых ошибок.

- Пост-обработка (postprocessing/) — очистка ответа модели (Markdown, преамбулы, обрезка по словам).

- Конфигурация (config/) — настройки через .env и pydantic-settings.

## 🚀 Запуск проекта

### 1. Установка зависимостей
```
bash

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
### 2. Настройка зависимостей 
Скопируй .env.example в .env и заполни данные:

```
bash

cp .env.example .env
```
В файле .env укажи свой GIGACHAT_CREDENTIALS (ключ из личного кабинета Studio).

### 3. Запуск

```
bash

uvicorn main:app --reload
```
Сервис будет доступен по адресу http://127.0.0.1:8000. Автодокументация (Swagger UI) — http://127.0.0.1:8000/docs.

### API

#### POST /summarize
Создает краткое резюме текста.

Запрос:

```json
{
   "text": "GigaChat — это большая языковая модель от Сбера. Она умеет генерировать тексты, отвечать на вопросы и делать суммаризацию.",
   "max_words": 15
}
```
Успешный ответ (200 OK):

```json
{
   "summary": "GigaChat — это языковая модель от Сбера, умеющая делать суммаризацию.",
   "is_fallback": false,
   "word_count": 9
}
```
Fallback-ответ (200 OK, при недоступности LLM):

```json
{
   "summary": "Извините, сервис суммаризации временно недоступен.",
   "is_fallback": true,
   "word_count": 6
}
```
Ошибка валидации (422 Unprocessable Entity):

```json
{
   "detail": [
     {
       "type": "string_too_short",
       "loc": ["body", "text"],
       "msg": "String should have at least 10 characters",
       "input": "Коротко"
     }
   ]
}
```

#### Тестирование
В проекте настроены автоматические тесты (20 шт.) с использованием pytest и TestClient. LLM-клиент замокан, поэтому тесты не требуют реального API-ключа и не тратят токены.

```
bash

pytest -v
```
Подробнее о сценариях ручного и автоматического тестирования см. в TESTING.md.

#### CI/CD
Настроен GitHub Actions (github/workflows/ci.yml):

- Запуск линтера ruff
- Запуск тестов pytest
- Проверка установки зависимостей


