
import asyncio

from sqlalchemy import select

from app.database.database import async_session
from app.database.models import User
from app.services.task_service import (
    get_or_create_user,
    create_task,
    get_user_tasks,
    complete_task,
)


async def test_task_service():
    # Используем отдельный тестовый ID
    test_user_id = 987654321012

    try:
        # 1. Создаём пользователя
        user = await get_or_create_user(test_user_id)
        assert user.telegram_id == test_user_id
        print("1. Создание пользователя — OK")

        # 2. Создаём задачу
        task = await create_task(
            user_id=test_user_id,
            title="Тестовая задача",
            description="Проверка работы сервиса",
            priority="high"
        )
        assert task.title == "Тестовая задача"
        print("2. Создание задачи — OK")

        # 3. Получаем список активных задач
        tasks = await get_user_tasks(test_user_id)
        assert any(t.id == task.id for t in tasks)
        print("3. Получение задач — OK")

        # 4. Завершаем задачу
        result = await complete_task(task.id, test_user_id)
        assert result is True
        print("4. Завершение задачи — OK")

        # 5. Проверяем новый статус
        completed_tasks = await get_user_tasks(
            test_user_id,
            status="completed"
        )
        assert any(t.id == task.id for t in completed_tasks)
        print("5. Проверка статуса — OK")

        print("\nВсе тесты успешно пройдены!")

    finally:
        # Удаляем тестового пользователя и связанные записи
        async with async_session() as session:
            result = await session.execute(
                select(User).where(
                    User.telegram_id == test_user_id
                )
            )
            user = result.scalar_one_or_none()

            if user is not None:
                await session.delete(user)
                await session.commit()


if __name__ == "__main__":
    asyncio.run(test_task_service())
