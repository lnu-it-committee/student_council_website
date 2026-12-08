from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.member import Member
from schemas.member import MemberCreate, MemberUpdate


async def get_members(db: AsyncSession) -> list[Member]:
    """Повертає всіх учасників, відсортованих за ``display_order`` та ``id``."""
    stmt = select(Member).order_by(Member.display_order.asc(), Member.id.asc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_member_by_id(db: AsyncSession, member_id: int) -> Member | None:
    """Повертає учасника за ``id`` або ``None``."""
    result = await db.execute(select(Member).where(Member.id == member_id))
    return result.scalar_one_or_none()


async def create_member(db: AsyncSession, data: MemberCreate) -> Member:
    """Створює нового учасника Студради."""
    member = Member(**data.model_dump())
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def update_member(
    db: AsyncSession,
    member_id: int,
    data: MemberUpdate,
) -> Member | None:
    """Оновлює лише передані поля. Повертає ``None``, якщо учасника не знайдено."""
    member = await get_member_by_id(db, member_id)
    if member is None:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(member, field, value)
    await db.commit()
    await db.refresh(member)
    return member


async def delete_member(db: AsyncSession, member_id: int) -> bool:
    """Видаляє учасника. Повертає ``True``, якщо видалено, або ``False``."""
    member = await get_member_by_id(db, member_id)
    if member is None:
        return False
    await db.delete(member)
    await db.commit()
    return True
