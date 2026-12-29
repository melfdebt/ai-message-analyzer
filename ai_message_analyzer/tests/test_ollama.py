
import asyncio

from app.ai.analyzer import analyzer


async def main():
    messages = [
        "Завтра нужно закончить лабораторную по математике.",
        "До 30 декабря подготовить презентацию, а ещё написать отчёт.",
        "Сегодня хорошая погода, хочется погулять.",
        "Нужно подготовиться к экзамену, но пока не знаю когда."
    ]

    for message in messages:
        print("\nСообщение:", message)

        result = await analyzer.analyze(message)

        print("Результат:")
        print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
