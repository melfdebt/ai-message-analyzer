
import asyncio

from app.ai.analyzer import analyzer


async def test_analyzer():
    messages = [
        "Завтра нужно закончить лабораторную по математике.",
        "До 30 декабря подготовить презентацию, а ещё написать отчёт.",
        "Сегодня хорошая погода, хочется погулять.",
        "Нужно подготовиться к экзамену, но пока не знаю когда.",
        "Напомни, что я хотел сделать на прошлой неделе."
    ]

    for index, message in enumerate(messages, start=1):
        result = await analyzer.analyze(message)

        print(f"\nТест {index}")
        print("Сообщение:", message)
        print("Найдено задач:", len(result.tasks))
        print("Результат:", result.model_dump())


if __name__ == "__main__":
    asyncio.run(test_analyzer())
