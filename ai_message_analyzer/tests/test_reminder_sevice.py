
import asyncio
from datetime import datetime, timedelta, timezone

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.reminder_service import create_reminders


async def test_reminders():
    test_user_id = 999999999

    async with async_session() as session:
        user = User(telegram_id=test_user_id, timezone="UTC")
        session.add(user)
        await session.commit()

        task = Task(
            user_id=test_user_id,
            title="Тестовая задача",
            deadline=datetime.now(timezone.utc) + timedelta(days=5),
            source="manual"
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

        task_id = task.id

    try:
        await create_reminders(task_id)

        async with async_session() as session:
            reminders = await session.execute(
                select(Reminder).where(Reminder.task_id == task_id)
            )
            reminders = list(reminders.scalars().all())

            print("Количество напоминаний:", len(reminders))

            for reminder in reminders:
                print(
                    f"За {reminder.days_before} дн. — "
                    f"{reminder.status}"
                )

            assert len(reminders) == 3
            assert all(r.status == "pending" for r in reminders)

        print("Тест создания напоминаний пройден!")

    finally:
        async with async_session() as session:
            await session.execute(
                delete(Reminder).where(Reminder.task_id == task_id)
            )
            await session.execute(
                delete(Task).where(Task.id == task_id)
            )
            await session.execute(
                delete(User).where(User.telegram_id == test_user_id)
            )
            await session.commit()


if __name__ == "__main__":
    from sqlalchemy import select, delete
    asyncio.run(test_reminders())
