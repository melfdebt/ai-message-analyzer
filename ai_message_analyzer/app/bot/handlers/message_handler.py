
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.services.message_service import process_message
from app.services.task_service import (
    get_user_tasks,
    create_task,
)
from app.services.date_parser import parse_deadline
from app.services.task_service import (
    get_user_tasks,
    create_task,
    complete_task,
)

router = Router()



@router.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(
        "🤖 Я помогу тебе вести список задач и напоминать о дедлайнах.\n\n"
        "Доступные команды:\n\n"
        "/help — показать эту справку\n"
        "/tasks — посмотреть активные задачи\n"
        "/add — создать задачу вручную\n\n"
        "Как пользоваться:\n\n"
        "1. Просто отправь мне сообщение с задачей:\n"
        "«Завтра нужно закончить лабораторную»\n\n"
        "2. Чтобы добавить задачу вручную, используй формат:\n"
        "/add Название задачи | ДД.ММ.ГГГГ\n\n"
        "Например:\n"
        "/add Подготовить презентацию | 30.12.2026\n\n"
        "Я буду отправлять напоминания за 3 дня, "
        "за 1 день и в день дедлайна."
    )



@router.message(Command("tasks"))
async def tasks_handler(message: Message):
    tasks = await get_user_tasks(
        user_id=message.from_user.id
    )

    if not tasks:
        await message.answer("У тебя пока нет активных задач.")
        return

    response = ["📋 Твои активные задачи:\n"]

    for index, task in enumerate(tasks, start=1):
        deadline = (
            task.deadline.strftime("%d.%m.%Y %H:%M")
            if task.deadline
            else "не указан"
        )

        response.append(
            f"{index}. {task.title}\n"
            f"   Категория: {task.category}\n"
            f"   Приоритет: {task.priority}\n"
            f"   Дедлайн: {deadline}"
        )

    await message.answer("\n\n".join(response))


@router.message(Command("add"))
async def add_handler(message: Message):
    if not message.from_user:
        return

    text = message.text or ""
    content = text.partition(" ")[2].strip()

    if not content or "|" not in content:
        await message.answer(
            "Формат команды:\n"
            "/add Название задачи | ДД.ММ.ГГГГ\n\n"
            "Например:\n"
            "/add Подготовить презентацию | 30.12.2026"
        )
        return

    title, deadline_text = [
        part.strip() for part in content.split("|", maxsplit=1)
    ]

    if not title or not deadline_text:
        await message.answer(
            "Укажи и название задачи, и дедлайн."
        )
        return

    deadline, status = parse_deadline(deadline_text)

    if status != "parsed" or deadline is None:
        await message.answer(
            "Не удалось распознать дату. "
            "Используй формат ДД.ММ.ГГГГ."
        )
        return

    if deadline.date() < datetime.now(deadline.tzinfo).date():
        await message.answer(
            "Эта дата уже прошла. Укажи будущий дедлайн."
        )
        return

    await create_task(
        user_id=message.from_user.id,
        title=title,
        category="other",
        priority="medium",
        deadline=deadline,
        source="manual"
    )

    await message.answer(
        f"✅ Задача добавлена!\n\n"
        f"Название: {title}\n"
        f"Дедлайн: {deadline.strftime('%d.%m.%Y %H:%M')}\n"
        f"Напоминания созданы автоматически."
    )

@router.message(Command("done"))
async def done_handler(message: Message):
    if not message.from_user:
        return

    parts = (message.text or "").split(maxsplit=1)

    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer(
            "Укажи номер задачи из списка /tasks.\n\n"
            "Например: /done 2"
        )
        return

    task_number = int(parts[1])

    tasks = await get_user_tasks(
        user_id=message.from_user.id
    )

    if task_number < 1 or task_number > len(tasks):
        await message.answer(
            "Задача с таким номером не найдена. "
            "Проверь список командой /tasks."
        )
        return

    task = tasks[task_number - 1]

    await complete_task(
        task_id=task.id,
        user_id=message.from_user.id
    )

    await message.answer(
        f"✅ Задача выполнена!\n\n{task.title}"
    )


@router.message()
async def handle_message(message: Message):
    if not message.from_user:
        return

    if not message.text:
        await message.answer("Пожалуйста, отправь текстовое сообщение.")
        return

    result = await process_message(
        telegram_id=message.from_user.id,
        message_text=message.text
    )

    response = [result["summary"]]

    if result["saved_tasks"]:
        response.append("\nДобавлены задачи:")

        for task in result["saved_tasks"]:
            deadline = (
                task.deadline.strftime("%d.%m.%Y %H:%M")
                if task.deadline
                else "срок не указан"
            )

            response.append(f"• {task.title} — {deadline}")

    if result["clarification_tasks"]:
        response.append("\nНе удалось распознать срок:")

        for task in result["clarification_tasks"]:
            response.append(f"• {task['title']}")

    if result["overdue_tasks"]:
        response.append("\nУ этих задач указаны прошедшие сроки:")

        for task in result["overdue_tasks"]:
            response.append(f"• {task['title']}")

    if not result["saved_tasks"] and not result["clarification_tasks"] and not result["overdue_tasks"]:
        response.append("\nНовых задач не найдено.")

    await message.answer("\n".join(response))

# Импортируем datetime для проверки дедлайна.
from datetime import datetime




