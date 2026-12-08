"""CRUD-функції для облікових записів адміністраторів (таблиця ``users``).

Використовуються роутером ``routers/admins.py`` та початковою ініціалізацією
базових акаунтів у ``core/init_admins.py``. Email завжди порівнюється без
урахування регістру — так само, як під час входу в ``POST /auth/login``.
"""

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import hash_password
from models.user import User


class DuplicateEmailError(Exception):
    """Виняток, коли адміністратор із таким email уже існує."""


async def get_users(db: AsyncSession) -> list[User]:
    """Повертає всіх адміністраторів, відсортованих за ``id`` (у порядку додавання)."""
    result = await db.execute(select(User).order_by(User.id.asc()))
    return list(result.scalars().all())


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Повертає адміністратора за ``id`` або ``None``, якщо його немає."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """Повертає адміністратора за email (без урахування регістру) або ``None``."""
    result = await db.execute(
        select(User).where(func.lower(User.email) == email.strip().lower()),
    )
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
    full_name: str | None = None,
    role: str | None = None,
) -> User:
    """Створює активного адміністратора з ``bcrypt``-хешем пароля.

    Email зберігається обрізаним і в нижньому регістрі. Якщо такий email
    уже є, підіймає ``DuplicateEmailError``. Помилка унікальності з бази
    (``IntegrityError``) теж перетворюється на ``DuplicateEmailError`` — це
    покриває випадок, коли два запити одночасно створюють той самий email
    і обидва пройшли попередню перевірку.
    """
    normalized_email = email.strip().lower()
    if await get_user_by_email(db, normalized_email) is not None:
        raise DuplicateEmailError("Адміністратор з таким email уже існує")

    user = User(
        email=normalized_email,
        hashed_password=hash_password(password),
        full_name=full_name,
        role=role,
        is_active=True,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise DuplicateEmailError("Адміністратор з таким email уже існує") from exc
    await db.refresh(user)
    return user


async def delete_user(db: AsyncSession, user: User) -> None:
    """Видаляє обліковий запис адміністратора з бази."""
    await db.delete(user)
    await db.commit()
