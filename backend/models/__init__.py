"""SQLAlchemy-моделі бекенду.

Кожна нова модель має бути імпортована тут. Пакет також реекспортує
``Base``: ``alembic/env.py`` робить ``from models import Base``, і разом
з ``Base`` підвантажуються всі моделі — саме так Alembic «бачить» усі
таблиці в ``Base.metadata`` під час ``alembic revision --autogenerate``.
Модель, яку тут забули імпортувати, не потрапить у міграцію.
"""

from database import Base
from models.document import Document, DocumentCategory
from models.feedback import Feedback
from models.member import Member
from models.news import News, NewsSource
from models.user import User

__all__ = [
    "Base",
    "Feedback",
    "News",
    "NewsSource",
    "User",
    "Document",
    "DocumentCategory",
    "Member",
]
