"""CRUD-функції для роботи з таблицею звернень студентів (``feedback``)."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.feedback import Feedback
from schemas.feedback import FeedbackCreate, FeedbackUpdate


async def create_feedback(db: AsyncSession, data: FeedbackCreate) -> Feedback:
    """Зберігає нове звернення студента в базі даних."""
    feedback = Feedback(
        student_name=data.student_name,
        contact_info=data.contact_info,
        subject=data.subject,
        message=data.message,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)
    return feedback


async def get_feedback_list(
    db: AsyncSession,
    *,
    skip: int = 0,
    limit: int = 50,
) -> list[Feedback]:
    """Повертає список звернень, відсортований від найновіших до найстаріших."""
    stmt = (
        select(Feedback)
        .order_by(Feedback.created_at.desc(), Feedback.id.desc())
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def update_feedback_resolved(
    db: AsyncSession, feedback_id: int, payload: FeedbackUpdate
) -> Feedback | None:

    feedback = await db.get(Feedback, feedback_id)
    if feedback is None:
        return None
    if not feedback.is_resolved != payload.is_resolved:
        feedback.is_resolved = payload.is_resolved
        await db.commit()
        await db.refresh(feedback)
    return feedback


async def delete_feedback(db: AsyncSession, feedback_id: int) -> bool:
    feedback = await db.get(Feedback, feedback_id)
    if feedback is None:
        return False
    await db.delete(feedback)
    await db.commit()
    return True
