
import asyncio
from datetime import datetime, timedelta, timezone

from aiogram import Bot
from sqlalchemy import select

from config import settings
from app.database.database import async_session
from app.database.models import Reminder, Task, User


async def prepare_test():
    telegram_id = 5047027516

    async with async_session() as session:
        user = await session.get(User, telegram_id)

        if user is None:
            raise ValueError("Сначала запусти бота через Telegram.")

        user.reminders_enabled = True

        task = Task(
            user_id=telegram_id,
            title="Проверка автоматического планировщика",
            category="study",
            priority="medium",
            deadline=datetime.now(timezone.utc) + timedelta(days=1),
            status="active",
            source="manual"
        )

        session.add(task)
        await session.commit()
        await session.refresh(task)

        reminder = Reminder(
            task_id=task.id,
            days_before=0,
            remind_at=datetime.now(timezone.utc) + timedelta(seconds=40),
            status="pending"
        )

        session.add(reminder)
        await session.commit()

        print("Тестовая задача создана.")
        print("Напоминание должно прийти примерно через 40 секунд.")


async def main():
    await prepare_test()

    bot = Bot(token=settings.BOT_TOKEN)

    try:
        # Оставляем тестовую программу работающей,
        # пока основной бот самостоятельно проверяет базу.
        await asyncio.sleep(90)

        async with async_session() as session:
            result = await session.execute(
                select(Reminder)
                .join(Task)
                .where(
                    Task.title == "Проверка автоматического планировщика"
                )
            )

            reminders = list(result.scalars().all())

            for reminder in reminders:
                print("Итоговый статус:", reminder.status)

    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
