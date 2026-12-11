from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.member import Member
from schemas.member import MemberCreate, MemberUpdate


async def get_members(db: AsyncSession, *, skip: int = 0, limit: int = 100) -> list[Member]:
    stmt = (
        select(Member)
        .order_by(Member.display_order.asc(), Member.id.asc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_member_by_id(db: AsyncSession, member_id: int) -> Member | None:
    result = await db.execute(select(Member).where(Member.id == member_id))
    return result.scalar_one_or_none()


async def create_member(db: AsyncSession, data: MemberCreate) -> Member:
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
    member = await get_member_by_id(db, member_id)
    if member is None:
        return None
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        return member
    for field, value in updates.items():
        setattr(member, field, value)
    await db.commit()
    await db.refresh(member)
    return member


async def delete_member(db: AsyncSession, member_id: int) -> bool:
    member = await get_member_by_id(db, member_id)
    if member is None:
        return False
    await db.delete(member)
    await db.commit()
    return True
