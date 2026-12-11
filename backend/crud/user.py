from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import hash_password_async
from models.user import User

UNIQUE_VIOLATION_PGCODE = "23505"
USERS_EMAIL_INDEX = "ix_users_email"


class DuplicateEmailError(Exception):
    pass


def is_duplicate_email_error(exc: IntegrityError) -> bool:
    if getattr(exc.orig, "pgcode", None) != UNIQUE_VIOLATION_PGCODE:
        return False
    cause = getattr(exc.orig, "__cause__", None)
    return getattr(cause, "constraint_name", None) == USERS_EMAIL_INDEX


async def get_users(db: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[User]:
    stmt = select(User).order_by(User.id.asc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(
        select(User).where(User.email == email.strip().lower()),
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
    normalized_email = email.strip().lower()
    if await get_user_by_email(db, normalized_email) is not None:
        raise DuplicateEmailError("Адміністратор з таким email уже існує")

    user = User(
        email=normalized_email,
        hashed_password=await hash_password_async(password),
        full_name=full_name,
        role=role,
        is_active=True,
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if is_duplicate_email_error(exc):
            raise DuplicateEmailError("Адміністратор з таким email уже існує") from exc
        raise
    await db.refresh(user)
    return user


async def delete_user(db: AsyncSession, user: User) -> None:
    await db.delete(user)
    await db.commit()
