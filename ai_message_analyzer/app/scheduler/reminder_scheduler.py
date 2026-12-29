
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select

from app.database.database import async_session
from app.database.models import Reminder, Task, User

from zoneinfo import ZoneInfo

MOSCOW_TZ = ZoneInfo("Europe/Moscow")


async def check_reminders(bot):
    """Проверяет наступившие напоминания и отправляет их."""

    now = datetime.now(timezone.utc)

    async with async_session() as session:
        result = await session.execute(
            select(Reminder, Task, User)
            .join(Task, Reminder.task_id == Task.id)
            .join(User, Task.user_id == User.telegram_id)
            .where(
                Reminder.status == "pending",
                Reminder.remind_at <= now,
                Task.status == "active",
                User.reminders_enabled == True
            )
        )

        reminders = result.all()

        for reminder, task, user in reminders:
            try:
                deadline = task.deadline

                if deadline.tzinfo is None:
                    deadline = deadline.replace(tzinfo=MOSCOW_TZ)

                deadline_text = deadline.astimezone(
                    MOSCOW_TZ
                ).strftime("%d.%m.%Y %H:%M")

                await bot.send_message(
                    user.telegram_id,
                    f"⏰ Напоминание!\n\n"
                    f"Задача: {task.title}\n"
                    f"Дедлайн: {deadline_text}"
                )

                reminder.status = "sent"
                reminder.sent_at = now

            except Exception as error:
                print(
                    f"Ошибка отправки напоминания "
                    f"для задачи {task.id}: {error}"
                )

        await session.commit()



def create_scheduler(bot):
    """Создаёт планировщик напоминаний."""

    scheduler = AsyncIOScheduler()

    scheduler.add_job(
        check_reminders,
        trigger="interval",
        seconds=30,
        args=[bot],
        id="reminder_checker",
        replace_existing=True
    )

    return scheduler
