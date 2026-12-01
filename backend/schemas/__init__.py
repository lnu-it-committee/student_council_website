"""Pydantic-схеми для валідації запитів і відповідей API."""

from schemas.news import NewsCreate, NewsResponse
from schemas.user import LoginRequest, TokenResponse, UserResponse

__all__ = [
    "LoginRequest",
    "NewsCreate",
    "NewsResponse",
    "TokenResponse",
    "UserResponse",
]
