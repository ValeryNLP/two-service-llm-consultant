import logging

from aiogram import Bot, Dispatcher

from app.core.config import settings
from app.bot.handlers import router

logger = logging.getLogger(__name__)

_bot: Bot | None = None
dp = Dispatcher()
dp.include_router(router)


def get_bot() -> Bot:
    global _bot
    if _bot is None:
        _bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    return _bot
