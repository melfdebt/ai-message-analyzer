import asyncio
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, select

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.reminder_service import create_reminders


async def test_reminders():
    # Отдельный ID, не совпадающий с ID других тестовых сценариев.
    test_user_id = 999999997
    task_id = None

    try:
        async with async_session() as session:
            user = await session.get(User, test_user_id)

            if user is None:
                session.add(User(
                    telegram_id=test_user_id,
                    timezone="UTC"
                ))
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

        await create_reminders(task_id)

        async with async_session() as session:
            result = await session.execute(
                select(Reminder).where(Reminder.task_id == task_id)
            )
            reminders = list(result.scalars().all())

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
            if task_id is not None:
                await session.execute(
                    delete(Reminder).where(Reminder.task_id == task_id)
                )
                await session.execute(
                    delete(Task).where(Task.id == task_id)
                )

            # Удаляем пользователя только если у него не осталось задач.
            remaining_task = await session.scalar(
                select(Task.id).where(Task.user_id == test_user_id).limit(1)
            )
            if remaining_task is None:
                await session.execute(
                    delete(User).where(User.telegram_id == test_user_id)
                )

            await session.commit()


if __name__ == "__main__":
    asyncio.run(test_reminders())
