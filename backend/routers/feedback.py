"""API-маршрути для звернень студентів із форми «Контакти» (``/feedback``)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from crud.feedback import create_feedback, get_feedback_list
from database import get_db
from models.feedback import Feedback
from models.user import User
from routers.auth import get_current_user
from schemas.feedback import FeedbackCreate, FeedbackResponse

router = APIRouter(prefix="/feedback", tags=["feedback"])

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
async def submit_feedback(payload: FeedbackCreate, db: DbSession) -> Feedback:
    """Приймає запитання чи звернення від студента (публічний ендпоінт)."""
    return await create_feedback(db, payload)


@router.get(
    "",
    response_model=list[FeedbackResponse],
    responses={401: {"description": "Необхідна авторизація"}},
)
async def list_feedback(
    db: DbSession,
    _current_user: CurrentUser,
    skip: Annotated[int, Query(ge=0, description="Кількість записів для пропуску")] = 0,
    limit: Annotated[
        int,
        Query(ge=1, le=200, description="Максимальна кількість записів у відповіді"),
    ] = 50,
) -> list[Feedback]:
    """Повертає звернення студентів для адміністратора (спочатку нові)."""
    return await get_feedback_list(db, skip=skip, limit=limit)
