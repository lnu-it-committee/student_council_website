from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status

from core.rate_limit import feedback_rate_limiter
from crud.feedback import (
    create_feedback,
    delete_feedback,
    get_feedback_list,
    update_feedback_resolved,
)
from models.feedback import Feedback
from routers.dependencies import (
    CurrentUser,
    DbSession,
    LimitQuery,
    PositiveInt32Path,
    SkipQuery,
)
from schemas.feedback import FeedbackCreate, FeedbackResponse, FeedbackUpdate
from services.telegram_notify import notify_telegram

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post(
    "",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    responses={429: {"description": "Забагато запитів"}},
)
async def submit_feedback(
    payload: FeedbackCreate,
    db: DbSession,
    background_tasks: BackgroundTasks,
    _rate_limit: Annotated[None, Depends(feedback_rate_limiter)],
) -> Feedback:
    feedback = await create_feedback(db, payload)

    text = (
        f"Нове звернення #{feedback.id}\n"
        f"Від {feedback.student_name or 'Анонім'} ({feedback.contact_info})\n"
        f"Тема: {feedback.subject}\n"
        f"{feedback.message}"
    )
    background_tasks.add_task(notify_telegram, text)
    return feedback


@router.get(
    "",
    response_model=list[FeedbackResponse],
    responses={401: {"description": "Необхідна авторизація"}},
)
async def list_feedback(
    db: DbSession,
    _current_user: CurrentUser,
    skip: SkipQuery = 0,
    limit: LimitQuery = 50,
) -> list[Feedback]:
    return await get_feedback_list(db, skip=skip, limit=limit)


@router.patch(
    "/{feedback_id}",
    response_model=FeedbackResponse,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Звернення не знайдено"},
    },
)
async def update_feedback(
    feedback_id: PositiveInt32Path,
    payload: FeedbackUpdate,
    db: DbSession,
    _current_user: CurrentUser,
) -> Feedback:
    feedback = await update_feedback_resolved(db, feedback_id, payload)
    if feedback is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Звернення не знайдено")

    return feedback


@router.delete(
    "/{feedback_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Звернення не знайдено"},
    },
)
async def delete_feedback_item(
    feedback_id: PositiveInt32Path,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    deleted = await delete_feedback(db, feedback_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Звернення не знайдено",
        )
