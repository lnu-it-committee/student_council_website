from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

from schemas.common import blank_to_none, reject_null_bytes

ShortText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=255),
    AfterValidator(reject_null_bytes),
]
MessageText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=5000),
    AfterValidator(reject_null_bytes),
]


class FeedbackCreate(BaseModel):
    student_name: str | None = Field(default=None, max_length=255)
    contact_info: ShortText
    subject: ShortText
    message: MessageText

    @field_validator("student_name", mode="before")
    @classmethod
    def normalize_student_name(cls, value: str | None) -> str | None:
        return reject_null_bytes(blank_to_none(value))


class FeedbackResponse(BaseModel):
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
