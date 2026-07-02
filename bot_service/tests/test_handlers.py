import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import fakeredis.aioredis


@pytest.fixture
def fake_redis():
    return fakeredis.aioredis.FakeRedis(decode_responses=True)


@pytest.fixture
def mock_message():
    msg = AsyncMock()
    msg.from_user = MagicMock()
    msg.from_user.id = 12345
    msg.chat = MagicMock()
    msg.chat.id = 12345
    msg.answer = AsyncMock()
    return msg


@pytest.mark.asyncio
async def test_token_command_saves_token(fake_redis, mock_message):
    from jose import jwt
    from app.core.config import settings
    token = jwt.encode({"sub": "1", "role": "user", "iat": 0, "exp": 9999999999}, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
    mock_message.text = f"/token {token}"

    with patch("app.bot.handlers.get_redis", return_value=fake_redis):
        from app.bot.handlers import handle_token
        await handle_token(mock_message)

    saved = await fake_redis.get("token:12345")
    assert saved == token
    mock_message.answer.assert_called_once_with("Токен сохранён. Теперь можно отправлять запросы модели.")


@pytest.mark.asyncio
async def test_message_without_token_rejected(fake_redis, mock_message):
    mock_message.text = "Hello LLM"
    with patch("app.bot.handlers.get_redis", return_value=fake_redis):
        from app.bot.handlers import handle_message
        await handle_message(mock_message)

    mock_message.answer.assert_called_once()
    call_text = mock_message.answer.call_args[0][0]
    assert "Токен не найден" in call_text


@pytest.mark.asyncio
@patch("app.bot.handlers.llm_request")
async def test_message_with_valid_token_calls_celery(mock_celery, fake_redis, mock_message):
    from jose import jwt
    from app.core.config import settings
    token = jwt.encode({"sub": "1", "role": "user", "iat": 0, "exp": 9999999999}, settings.JWT_SECRET, algorithm=settings.JWT_ALG)
    await fake_redis.set("token:12345", token)
    mock_message.text = "What is Python?"

    with patch("app.bot.handlers.get_redis", return_value=fake_redis):
        from app.bot.handlers import handle_message
        await handle_message(mock_message)

    mock_celery.delay.assert_called_once_with(tg_chat_id=12345, prompt="What is Python?")
    mock_message.answer.assert_called_once_with("Запрос принят. Ответ придёт следующим сообщением.")
