
from datetime import datetime

from sqlalchemy import select

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.reminder_service import create_reminders


async def get_or_create_user(
    telegram_id: int,
    timezone: str = "Europe/Moscow"
) -> User:
    """Находит пользователя или создаёт нового."""

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                telegram_id=telegram_id,
                timezone=timezone
            )
            session.add(user)
        else:
            user.timezone = timezone

        await session.commit()
        await session.refresh(user)

        return user


async def create_task(
    user_id: int,
    title: str,
    description: str | None = None,
    category: str = "other",
    priority: str = "medium",
    deadline: datetime | None = None,
    source: str = "message"
) -> Task:
    """Создаёт задачу и напоминания к ней."""

    async with async_session() as session:
        task = Task(
            user_id=user_id,
            title=title,
            description=description,
            category=category,
            priority=priority,
            deadline=deadline,
            source=source
        )

        session.add(task)
        await session.commit()
        await session.refresh(task)

        task_id = task.id

    # Создаём напоминания после сохранения задачи.
    if deadline is not None:
        await create_reminders(task_id)

    return task


async def get_user_tasks(
    user_id: int,
    status: str = "active"
) -> list[Task]:
    """Возвращает задачи пользователя."""

    async with async_session() as session:
        result = await session.execute(
            select(Task)
            .where(
                Task.user_id == user_id,
                Task.status == status
            )
            .order_by(Task.deadline.asc())
        )

        return list(result.scalars().all())


async def complete_task(
    task_id: int,
    user_id: int
) -> bool:
    """Завершает задачу и отменяет её напоминания."""

    async with async_session() as session:
        result = await session.execute(
            select(Task).where(
                Task.id == task_id,
                Task.user_id == user_id
            )
        )

        task = result.scalar_one_or_none()

        if task is None:
            return False

        task.status = "completed"

        reminders_result = await session.execute(
            select(Reminder).where(
                Reminder.task_id == task_id,
                Reminder.status == "pending"
            )
        )

        for reminder in reminders_result.scalars().all():
            reminder.status = "cancelled"

        await session.commit()

        return True

