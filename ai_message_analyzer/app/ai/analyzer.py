
import json

from openai import AsyncOpenAI

from app.ai.schemas import AnalysisResult, AnalyzedTask


class MockAnalyzer:
    """Тестовый анализатор, имитирующий работу ИИ."""

    async def analyze(self, message: str) -> AnalysisResult:
        text = message.strip()

        if not text:
            return AnalysisResult(
                tasks=[],
                message_summary="Пустое сообщение."
            )

        lowered = text.lower()

        if "хорошая погода" in lowered:
            return AnalysisResult(
                tasks=[],
                message_summary="Сообщение не содержит конкретных задач."
            )

        if "напомни" in lowered and "прошлой неделе" in lowered:
            return AnalysisResult(
                tasks=[],
                message_summary="Не удалось определить конкретную задачу."
            )

        if "лабораторную" in lowered:
            return AnalysisResult(
                tasks=[
                    AnalyzedTask(
                        title="Закончить лабораторную по математике",
                        category="study",
                        priority="high",
                        deadline_text="завтра"
                    )
                ],
                message_summary="Найдена задача по учёбе."
            )

        if "презентацию" in lowered and "отчёт" in lowered:
            return AnalysisResult(
                tasks=[
                    AnalyzedTask(
                        title="Подготовить презентацию",
                        category="study",
                        priority="medium",
                        deadline_text="до 30 декабря"
                    ),
                    AnalyzedTask(
                        title="Написать отчёт",
                        category="study",
                        priority="medium",
                        deadline_text="до 30 декабря"
                    )
                ],
                message_summary="Найдены две задачи."
            )

        if "экзамену" in lowered:
            return AnalysisResult(
                tasks=[
                    AnalyzedTask(
                        title="Подготовиться к экзамену",
                        category="study",
                        priority="medium",
                        deadline_text=None
                    )
                ],
                message_summary="Найдена задача без указанного срока."
            )

        return AnalysisResult(
            tasks=[],
            message_summary="Не удалось найти конкретные задачи."
        )


class OllamaAnalyzer:
    """Анализатор сообщений с помощью локальной модели Ollama."""

    def __init__(self):
        self.client = AsyncOpenAI(
            base_url="http://localhost:11434/v1",
            api_key="ollama"
        )

        self.model = "qwen2.5:3b"

    async def analyze(self, message: str) -> AnalysisResult:
        if not message.strip():
            return AnalysisResult(
                tasks=[],
                message_summary="Пустое сообщение."
            )

        system_prompt = """
        Ты — точный анализатор задач для приложения-планировщика.

        Твоя задача — извлечь ВСЕ конкретные задачи из сообщения пользователя.

        ПРАВИЛА ИЗВЛЕЧЕНИЯ:

        1. Каждое отдельное действие должно стать отдельной задачей.
           Например: "подготовить презентацию и написать отчёт"
           означает ДВЕ задачи.

        2. Не пропускай задачи, даже если в предложении
           используются слова "ещё", "также", "а потом", "и".

        3. В title записывай только само действие.
           Не включай в название сроки, даты и слова
           "завтра", "сегодня", "до пятницы".

        4. Категории:
   - study — учёба, экзамены, лабораторные,
     курсовые, учебные отчёты и презентации;
   - work — профессиональная деятельность,
     рабочие задачи и обязанности;
   - personal — личные дела и бытовые задачи;
   - other — если нельзя определить категорию.

5. Приоритет:
   - high — срок сегодня или завтра,
     либо пользователь прямо указывает на срочность;
   - medium — задача с обычным сроком
     или важная задача без срочности;
   - low — необязательная задача без срочного срока.

6. Сроки:
   - Если несколько задач перечислены в одном
     предложении и перед ними указан общий срок,
     назначь этот срок каждой задаче.
   - Например, "До 30 декабря подготовить презентацию,
     а ещё написать отчёт" означает, что обе задачи
     имеют срок "до 30 декабря".
   - Не придумывай сроки, если их нет.
   - Если срок не указан, deadline_text = null.

        7. Не создавай задачи из пожеланий, размышлений
           и обычных сообщений.

        8. Не считай уже выполненные задачи новыми.

        9. Если задач нет, верни пустой массив.

        10. Не добавляй одну задачу дважды.

        ОБЯЗАТЕЛЬНЫЙ ФОРМАТ JSON:

        {
          "tasks": [
            {
              "title": "Подготовить презентацию",
              "description": null,
              "category": "study",
              "priority": "medium",
              "deadline_text": "до 30 декабря"
            }
          ],
          "message_summary": "Найдена одна задача."
        }

        Ответ должен содержать только JSON.
        Не добавляй рассуждения, пояснения и Markdown.
        """

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )

            content = response.choices[0].message.content

            if not content:
                raise ValueError("Модель вернула пустой ответ.")

            data = json.loads(content)

            return AnalysisResult.model_validate(data)

        except Exception as error:
            print(f"Ошибка AI-анализатора: {error}")

            return AnalysisResult(
                tasks=[],
                message_summary=(
                    "Не удалось проанализировать сообщение. "
                    "Попробуй отправить его ещё раз."
                )
            )


# Пока используем настоящую локальную модель.
analyzer = OllamaAnalyzer()
