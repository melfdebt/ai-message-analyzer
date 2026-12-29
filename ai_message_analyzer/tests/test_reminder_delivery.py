
import asyncio
from datetime import datetime, timedelta, timezone

from config import settings
from aiogram import Bot

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.task_service import create_task
from app.scheduler.reminder_scheduler import check_reminders


async def test_reminder_delivery():
    test_user_id = 5047027516

    bot = Bot(token=settings.BOT_TOKEN)

    try:
        # Создаём тестового пользователя.
        async with async_session() as session:
            user = await session.get(User, test_user_id)

            if user is None:
                user = User(
                    telegram_id=test_user_id,
                    timezone="UTC"
                )
                session.add(user)
                await session.commit()

            user.reminders_enabled = True
            await session.commit()

        # Создаём задачу с дедлайном через минуту.
        task = await create_task(
            user_id=test_user_id,
            title="Проверка доставки напоминания",
            deadline=datetime.now(timezone.utc) + timedelta(minutes=1),
            source="manual"
        )

        # Делаем одно напоминание наступившим.
        async with async_session() as session:
            from sqlalchemy import select

            reminder = await session.scalar(
                select(Reminder).where(
                    Reminder.task_id == task.id,
                    Reminder.days_before == 0
                )
            )

            reminder.remind_at = datetime.now(timezone.utc) - timedelta(seconds=1)
            await session.commit()

        # Запускаем проверку вручную.
        await check_reminders(bot)

        # Проверяем статус.
        async with async_session() as session:
            from sqlalchemy import select

            reminder = await session.scalar(
                select(Reminder).where(
                    Reminder.task_id == task.id,
                    Reminder.days_before == 0
                )
            )

            print("Статус напоминания:", reminder.status)

            assert reminder.status == "sent"

            print("Тест доставки напоминания пройден!")

    finally:
        async with async_session() as session:
            from sqlalchemy import select, delete

            task_ids_result = await session.execute(
                select(Task.id).where(Task.user_id == test_user_id)
            )
            task_ids = list(task_ids_result.scalars().all())

            if task_ids:
                await session.execute(
                    delete(Reminder).where(
                        Reminder.task_id.in_(task_ids)
                    )
                )

            await session.execute(
                delete(Task).where(Task.user_id == test_user_id)
            )
            await session.commit()

        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(test_reminder_delivery())
