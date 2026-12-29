
from pydantic import BaseModel, Field


class AnalyzedTask(BaseModel):
    title: str = Field(
        description="Краткое название задачи"
    )

    description: str | None = Field(
        default=None,
        description="Дополнительные подробности задачи"
    )

    category: str = Field(
        default="other",
        description="Категория: study, work, personal или other"
    )

    priority: str = Field(
        default="medium",
        description="Приоритет: low, medium или high"
    )

    deadline_text: str | None = Field(
        default=None,
        description="Срок выполнения в исходной формулировке пользователя"
    )


class AnalysisResult(BaseModel):
    tasks: list[AnalyzedTask] = Field(
        default_factory=list,
        description="Список найденных задач"
    )

    message_summary: str = Field(
        description="Краткое содержание сообщения"
    )
