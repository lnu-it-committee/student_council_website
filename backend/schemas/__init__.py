"""Pydantic-схеми для валідації запитів і відповідей API."""

from schemas.feedback import FeedbackCreate, FeedbackResponse
from schemas.news import NewsCreate, NewsResponse
from schemas.user import LoginRequest, TokenResponse, UserResponse
from schemas.document import DocumentCreate, DocumentResponse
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
