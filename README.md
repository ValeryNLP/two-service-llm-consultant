# LLM-Consulting-System

Микросервисная система для проведения LLM-консультаций через Telegram-бот с JWT-аутентификацией.

## Структура проекта

```
llm-consulting-system/
├── auth_service/          # Сервис аутентификации и выдачи токенов
│   └── app/
│       ├── api/           # FastAPI-эндпоинты (register, login, me)
│       ├── core/          # Конфигурация, безопасность (bcrypt, JWT), исключения
│       ├── db/            # SQLAlchemy-модели, сессии (SQLite)
│       ├── repositories/  # Работа с БД (users)
│       ├── schemas/       # Pydantic-схемы запросов/ответов
│       └── usecases/      # Бизнес-логика (register, login, me)
│
├── bot_service/           # Telegram-бот + Celery-воркер
│   └── app/
│       ├── bot/           # aiogram: диспетчер, обработчики команд
│       ├── core/          # Конфигурация, валидация JWT
│       ├── infra/         # Клиенты Redis и Celery
│       ├── services/      # Клиент OpenRouter (LLM)
│       └── tasks/         # Celery-задачи (llm_request)
│
├── docker-compose.yml
└── README.md
```

## Архитектура

Проект разделён на два полностью независимых сервиса, связанных **только общим JWT_SECRET** (HS256). Между ними нет прямых HTTP-вызовов или общих БД.

**Auth Service** (FastAPI, порт 8000) — единственное место, где создаются пользователи и выпускаются JWT. SQLite, пароли хранятся только как bcrypt-хеш.

**Bot Service** — Telegram-бот на aiogram. Не хранит пользователей и не знает про пароли. Доверяет только JWT, выданному Auth Service. Запросы к LLM выполняются асинхронно через Celery + RabbitMQ.

**RabbitMQ** — брокер задач Celery. Задачи `llm_request` публикуются из бота и обрабатываются воркером.

**Redis** — хранит привязку JWT к Telegram user_id (`token:<user_id>` → `<jwt>`).

## Установка

```bash
cd auth_service && uv sync
cd ../bot_service && uv sync
docker compose up -d
```

Запуск сервисов (каждый в отдельном терминале):

```bash
cd auth_service && uv run uvicorn app.main:app --reload --port 8000
cd bot_service && uv run python -m app.bot.poller
cd bot_service && uv run celery -A app.infra.celery_app:celery_app worker --loglevel=info
```

## Переменные окружения

**auth_service/.env**: `JWT_SECRET` (общий секрет), `SQLITE_PATH`.

**bot_service/.env**: `TELEGRAM_BOT_TOKEN`, `OPENROUTER_API_KEY`, `JWT_SECRET` (тот же), `REDIS_URL`, `RABBITMQ_URL`.

## Эндпоинты Auth Service

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация (`email` + `password`) |
| POST | `/auth/login` | Логин (form-data), возвращает JWT |
| GET | `/auth/me` | Профиль по Bearer-токену |

## Команды бота

- `/token <jwt>` — авторизация (токен сохраняется в Redis)
- Любой текст — вопрос к LLM (требуется валидный токен)

## Тестирование

```bash
cd auth_service && uv run pytest tests/ -v
cd bot_service && uv run pytest tests/ -v
```

Все тесты работают без Docker и без сети — внешние зависимости замоканы (fakeredis, pytest-mock, respx).

## Скриншоты

**Auth Service**

![register](photos/register.png)
![login](photos/login.png)
![auth](photos/auth.png)
![me](photos/me.png)

**Telegram**

![telegram](photos/tg.png)

**RabbitMQ**

![rabbitmq](photos/rabbit.png)

**Тесты**

![tests](photos/tests.png)
