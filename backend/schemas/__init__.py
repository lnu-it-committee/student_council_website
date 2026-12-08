"""Pydantic-схеми для валідації запитів і відповідей API."""

from schemas.document import DocumentCreate, DocumentResponse
from schemas.feedback import FeedbackCreate, FeedbackResponse
from schemas.member import MemberCreate, MemberResponse, MemberUpdate
from schemas.news import NewsCreate, NewsResponse
from schemas.user import LoginRequest, TokenResponse, UserResponse

__all__ = [
    "FeedbackCreate",
    "FeedbackResponse",
    "LoginRequest",
    "MemberCreate",
    "MemberResponse",
    "MemberUpdate",
    "NewsCreate",
    "NewsResponse",
    "TokenResponse",
    "UserResponse",
    "DocumentCreate",
    "DocumentResponse",
]
