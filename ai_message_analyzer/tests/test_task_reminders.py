
import asyncio
from datetime import datetime, timedelta, timezone

from sqlalchemy import select, delete

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.task_service import create_task


async def test_task_reminders():
    test_user_id = 999999998

    try:
        async with async_session() as session:
            user = User(
                telegram_id=test_user_id,
                timezone="UTC"
            )
            session.add(user)
            await session.commit()

        task = await create_task(
            user_id=test_user_id,
            title="Автоматическое создание напоминаний",
            deadline=datetime.now(timezone.utc) + timedelta(days=5),
            source="manual"
        )

        async with async_session() as session:
            result = await session.execute(
                select(Reminder).where(
                    Reminder.task_id == task.id
                )
            )
            reminders = list(result.scalars().all())

            print("Задача создана:", task.title)
            print("Количество напоминаний:", len(reminders))

            assert len(reminders) == 3

            print("Автоматическое создание напоминаний работает!")

    finally:
        async with async_session() as session:
            result = await session.execute(
                select(Task.id).where(Task.user_id == test_user_id)
            )
            task_ids = list(result.scalars().all())

            if task_ids:
                await session.execute(
                    delete(Reminder).where(
                        Reminder.task_id.in_(task_ids)
                    )
                )

            await session.execute(
                delete(Task).where(Task.user_id == test_user_id)
            )
            await session.execute(
                delete(User).where(User.telegram_id == test_user_id)
            )
            await session.commit()


if __name__ == "__main__":
    asyncio.run(test_task_reminders())
