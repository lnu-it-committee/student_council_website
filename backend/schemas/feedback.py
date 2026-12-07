"""Pydantic-схеми для звернень студентів (``/feedback``).

Використовуються роутером ``routers/feedback.py`` для перевірки даних,
надісланих із форми на сторінці «Контакти», та серіалізації відповідей.
"""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
]
MessageText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=5000),
]


class FeedbackCreate(BaseModel):
    """Тіло запиту для надсилання звернення студентом (``POST /feedback``).

    Атрибути:
        student_name: Ім'я студента (до 255 символів). Порожнє або відсутнє —
            звернення вважається анонімним.
        contact_info: Email або Telegram для відповіді (від 1 до 255 символів).
        subject: Тема звернення (від 1 до 255 символів).
        message: Текст звернення (від 1 до 5000 символів).
    """

    student_name: str | None = Field(default=None, max_length=255)
    contact_info: ShortText
    subject: ShortText
    message: MessageText

    @field_validator("student_name", mode="before")
    @classmethod
    def normalize_student_name(cls, value: str | None) -> str | None:
        """Перетворює порожній рядок або пробіли в ``student_name`` на ``None``."""
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value


class FeedbackResponse(BaseModel):
    """Схема відповіді з даними звернення.

    Атрибути:
        id: Ідентифікатор звернення.
        student_name: Ім'я студента або ``None`` для анонімних звернень.
        contact_info: Email або Telegram для відповіді.
        subject: Тема звернення.
        message: Текст звернення.
        created_at: Дата й час надходження звернення.
        is_resolved: Чи опрацьоване звернення.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    student_name: str | None
    contact_info: str
    subject: str
    message: str
    created_at: datetime
    is_resolved: bool


class FeedbackUpdate(BaseModel):
    is_resolved: bool = True
