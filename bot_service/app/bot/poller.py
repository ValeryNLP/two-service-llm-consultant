import asyncio
import logging

from app.bot.dispatcher import dp, get_bot


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = get_bot()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
