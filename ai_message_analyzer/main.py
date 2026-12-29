
import asyncio
import socket
from aiogram.client.session.aiohttp import AiohttpSession

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message

from config import settings
from app.database.database import init_db, close_db
from app.bot.handlers.message_handler import router
from app.scheduler.reminder_scheduler import create_scheduler


async def main():
    await init_db()

    session = AiohttpSession()
    session._connector_init["family"] = socket.AF_INET

    bot = Bot(
        token=settings.BOT_TOKEN,
        session=session
    )
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def start_handler(message: Message):
        await message.answer(
            "Привет! Я AI Message Analyzer.\n\n"
            "Я помогу анализировать сообщения, "
            "выделять задачи и следить за дедлайнами."
        )

    dp.include_router(router)

    scheduler = create_scheduler(bot)
    scheduler.start()

    print("Бот запущен!")
    print("Планировщик напоминаний запущен!")

    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
