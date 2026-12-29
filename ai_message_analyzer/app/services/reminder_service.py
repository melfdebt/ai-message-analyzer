
from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.database.database import async_session
from app.database.models import Reminder, Task


REMINDER_DAYS = [3, 1, 0]


from zoneinfo import ZoneInfo

MOSCOW_TZ = ZoneInfo("Europe/Moscow")


async def create_reminders(task_id: int):
    """
    Создаёт напоминания для задачи:
    за 3 дня, за 1 день и в день дедлайна.
    """

    async with async_session() as session:
        task = await session.scalar(
            select(Task).where(Task.id == task_id)
        )

        if task is None or task.deadline is None:
            return

        deadline = task.deadline

        # Если дата из SQLite без часового пояса,
        # считаем её московским временем.
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=MOSCOW_TZ)

        # Переводим дедлайн в UTC для хранения.
        deadline = deadline.astimezone(timezone.utc)

        now = datetime.now(timezone.utc)

        for days in REMINDER_DAYS:
            remind_at = deadline - timedelta(days=days)

            if remind_at <= now:
                continue

            existing = await session.scalar(
                select(Reminder).where(
                    Reminder.task_id == task_id,
                    Reminder.days_before == days
                )
            )

            if existing is not None:
                continue

            reminder = Reminder(
                task_id=task_id,
                days_before=days,
                remind_at=remind_at,
                status="pending"
            )

            session.add(reminder)

        await session.commit()