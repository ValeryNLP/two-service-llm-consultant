import logging

from aiogram import Router, types
from aiogram.filters import CommandStart, Command

from app.infra.redis import get_redis
from app.core.jwt import decode_and_validate
from app.tasks.llm_tasks import llm_request

router = Router()
logger = logging.getLogger(__name__)

WELCOME_TEXT = (
    "Это бот с доступом к большой языковой модели по JWT-токену.\n\n"
    "Сначала отправьте токен командой: /token <JWT>\n"
    "Потом просто напишите вопрос и я с удовольствием вам отвечу!"
)


@router.message(CommandStart())
async def handle_start(message: types.Message):
    await message.answer(WELCOME_TEXT)


@router.message(Command("token"))
async def handle_token(message: types.Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Использование: /token <JWT>\nПолучите токен в Auth Service.")
        return
    token = parts[1].strip()
    try:
        decode_and_validate(token)
    except ValueError as e:
        await message.answer(f"Неверный токен: {e}\nПолучите токен в Auth Service.")
        return
    redis = await get_redis()
    await redis.set(f"token:{message.from_user.id}", token)
    await message.answer("Токен сохранён. Теперь можно отправлять запросы модели.")


@router.message()
async def handle_message(message: types.Message):
    redis = await get_redis()
    token = await redis.get(f"token:{message.from_user.id}")
    if not token:
        await message.answer(
            "Токен не найден. Сначала авторизуйтесь:\n"
            "1. Зарегистрируйтесь в Auth Service (Swagger: http://host:8000/docs)\n"
            "2. Отправьте /token <ваш_jwt>"
        )
        return
    try:
        decode_and_validate(token)
    except ValueError:
        await redis.delete(f"token:{message.from_user.id}")
        await message.answer("Токен истёк или неверен. Пройдите авторизацию заново: /token <jwt>")
        return
    llm_request.delay(tg_chat_id=message.chat.id, prompt=message.text)
    await message.answer("Запрос принят. Ответ придёт следующим сообщением.")
