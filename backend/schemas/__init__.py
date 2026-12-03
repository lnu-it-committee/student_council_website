"""Pydantic-схеми для валідації запитів і відповідей API."""

from schemas.document import DocumentCreate, DocumentResponse
from schemas.feedback import FeedbackCreate, FeedbackResponse
from schemas.news import NewsCreate, NewsResponse
from schemas.user import LoginRequest, TokenResponse, UserResponse

__all__ = [
    "FeedbackCreate",
    "FeedbackResponse",
    "LoginRequest",
    "NewsCreate",
    "NewsResponse",
    "TokenResponse",
    "UserResponse",
    "DocumentCreate",
    "DocumentResponse",
]
