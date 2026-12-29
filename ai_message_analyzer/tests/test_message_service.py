import asyncio

from sqlalchemy import delete, select

from app.database.database import async_session
from app.database.models import User, Task, Reminder
from app.services.message_service import process_message


TEST_TELEGRAM_ID = 999999999


async def cleanup():
    """Удаляет тестовые данные после проверки."""
    async with async_session() as session:
        task_ids = select(Task.id).where(
            Task.user_id == TEST_TELEGRAM_ID
        )

        await session.execute(
            delete(Reminder).where(
                Reminder.task_id.in_(task_ids)
            )
        )

        await session.execute(
            delete(Task).where(
                Task.user_id == TEST_TELEGRAM_ID
            )
        )

        await session.execute(
            delete(User).where(
                User.telegram_id == TEST_TELEGRAM_ID
            )
        )

        await session.commit()


async def run_tests():
    await cleanup()

    try:
        # Тест 1. Сообщение с распознаваемым сроком
        result = await process_message(
            TEST_TELEGRAM_ID,
            "Завтра нужно закончить лабораторную по математике."
        )

        print("\nТЕСТ 1. Сообщение со сроком")
        print("Сохранено задач:", len(result["saved_tasks"]))
        print("Задачи:", [
            task.title for task in result["saved_tasks"]
        ])

        assert len(result["saved_tasks"]) == 1
        assert result["saved_tasks"][0].deadline is not None

        # Тест 2. Несколько задач
        result = await process_message(
            TEST_TELEGRAM_ID,
            "До 30 декабря подготовить презентацию, "
            "а ещё написать отчёт."
        )

        print("\nТЕСТ 2. Несколько задач")
        print("Сохранено задач:", len(result["saved_tasks"]))

        assert len(result["saved_tasks"]) == 2

        # Тест 3. Сообщение без задач
        result = await process_message(
            TEST_TELEGRAM_ID,
            "Сегодня хорошая погода, хочется погулять."
        )

        print("\nТЕСТ 3. Сообщение без задач")
        print("Сохранено задач:", len(result["saved_tasks"]))

        assert len(result["saved_tasks"]) == 0

        # Тест 4. Задача без срока
        result = await process_message(
            TEST_TELEGRAM_ID,
            "Нужно подготовиться к экзамену, "
            "но пока не знаю когда."
        )

        print("\nТЕСТ 4. Задача без срока")
        print("Сохранено задач:", len(result["saved_tasks"]))

        assert len(result["saved_tasks"]) == 1
        assert result["saved_tasks"][0].deadline is None

        # Проверяем общее количество записей
        async with async_session() as session:
            tasks = await session.scalars(
                select(Task).where(
                    Task.user_id == TEST_TELEGRAM_ID
                )
            )

            all_tasks = list(tasks)

        print("\nВсего сохранено задач:", len(all_tasks))
        assert len(all_tasks) == 4

        print("\nВсе тесты успешно пройдены!")

    finally:
        await cleanup()


if __name__ == "__main__":
    asyncio.run(run_tests())