"""Pydantic-схеми для валідації запитів і відповідей API."""

from schemas.news import NewsCreate, NewsResponse
from schemas.user import LoginRequest, TokenResponse, UserResponse
from schemas.document import DocumentCreate, DocumentResponse
__all__ = [
    "LoginRequest",
    "NewsCreate",
    "NewsResponse",
    "TokenResponse",
    "UserResponse",
    "DocumentCreate",
    "DocumentResponse",
]
