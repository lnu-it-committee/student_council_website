from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StringConstraints, field_validator

from models.document import DocumentCategory
from schemas.common import reject_null_bytes, validate_http_url

NonEmptyTitle = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=500),
    AfterValidator(reject_null_bytes),
]
FileUrl = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=2048),
]


class DocumentCreate(BaseModel):
    title: NonEmptyTitle
    category: DocumentCategory
    file_url: FileUrl

    @field_validator("file_url", mode="after")
    @classmethod
    def ensure_http_url(cls, value: str) -> str:
        return validate_http_url(value)


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    category: DocumentCategory
    file_url: str
    published_at: datetime
