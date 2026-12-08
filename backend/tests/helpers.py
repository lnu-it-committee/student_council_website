"""Спільні константи та допоміжні функції для тестів.

Винесені окремо від ``conftest.py``, бо pytest не рекомендує імпортувати
``conftest.py`` напряму: у деяких режимах (``--import-mode=importlib``,
поява ``tests/__init__.py``, запуск з іншого каталогу) такий імпорт
ламається або завантажує ``conftest.py`` двічі як два різні модулі.
Тести й фікстури імпортують усе потрібне звідси: ``from tests.helpers import ...``.
"""

from collections.abc import Awaitable, Callable

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "admin-password-1"

MakeAdmin = Callable[..., Awaitable[int]]


async def create_admin(
    email: str = ADMIN_EMAIL,
    password: str = ADMIN_PASSWORD,
    *,
    is_active: bool = True,
) -> int:
    """Створює адміністратора прямо в базі (з ``bcrypt``-хешем) і повертає його ``id``.

    Email нормалізується так само, як у робочому коді (обрізаються пробіли,
    нижній регістр), щоб у тестовій базі не з'являлися записи, які
    застосунок сам ніколи б не створив.
    """
    from core.security import hash_password
    from database import SessionLocal
    from models.user import User

    async with SessionLocal() as session:
        user = User(
            email=email.strip().lower(),
            hashed_password=hash_password(password),
            is_active=is_active,
        )
        session.add(user)
        await session.commit()
        return user.id


async def set_admin_active(admin_id: int, *, is_active: bool) -> None:
    """Вмикає або вимикає наявного адміністратора прямо в базі."""
    from sqlalchemy import update

    from database import SessionLocal
    from models.user import User

    async with SessionLocal() as session:
        await session.execute(update(User).where(User.id == admin_id).values(is_active=is_active))
        await session.commit()


async def delete_admin(admin_id: int) -> None:
    """Видаляє адміністратора прямо з бази."""
    from sqlalchemy import delete

    from database import SessionLocal
    from models.user import User

    async with SessionLocal() as session:
        await session.execute(delete(User).where(User.id == admin_id))
        await session.commit()
