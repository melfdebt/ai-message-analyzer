
from app.ai.analyzer import analyzer
from app.services.date_parser import parse_deadline
from app.services.task_service import (
    get_or_create_user,
    create_task,
)
from app.services.reminder_service import create_reminders

async def process_message(
    telegram_id: int,
    message_text: str,
    timezone: str = "Europe/Moscow"
) -> dict:
    """
    Анализирует сообщение и сохраняет задачи,
    если их сроки удалось корректно обработать.
    """

    # Этап 1. Получаем или создаём пользователя
    await get_or_create_user(telegram_id, timezone)

    # Этап 2. Анализируем сообщение
    analysis = await analyzer.analyze(message_text)

    saved_tasks = []
    clarification_tasks = []
    overdue_tasks = []

    # Этап 3. Обрабатываем найденные задачи
    for analyzed_task in analysis.tasks:

        deadline, deadline_status = parse_deadline(
            analyzed_task.deadline_text,
            timezone
        )

        # Срок неоднозначен — просим уточнение,
        # пока не сохраняем задачу.
        if deadline_status == "ambiguous":
            clarification_tasks.append({
                "title": analyzed_task.title,
                "deadline_text": analyzed_task.deadline_text
            })
            continue

        # Срок уже прошёл — не создаём задачу автоматически.
        if deadline_status == "past":
            overdue_tasks.append({
                "title": analyzed_task.title,
                "deadline": deadline
            })
            continue

        # Сохраняем задачу
        task = await create_task(
            user_id=telegram_id,
            title=analyzed_task.title,
            description=analyzed_task.description,
            category=analyzed_task.category,
            priority=analyzed_task.priority,
            deadline=deadline,
            source="message"
        )

        saved_tasks.append(task)

        if deadline is not None:
            await create_reminders(task.id)

    return {
        "summary": analysis.message_summary,
        "saved_tasks": saved_tasks,
        "clarification_tasks": clarification_tasks,
        "overdue_tasks": overdue_tasks
    }
