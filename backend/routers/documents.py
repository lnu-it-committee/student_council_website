from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from crud.documents import (
    create_document,
    delete_document,
    get_documents_list,
)

from database import get_db
from models.document import Document, DocumentCategory
from models.user import User
from routers.auth import get_current_user
from schemas.document import DocumentCreate, DocumentResponse

router = APIRouter(prefix="/documents", tags=["documents"])

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    db: DbSession,
    category: Annotated[
        DocumentCategory | None,
        Query(description="Фільтр за категорією: Положення, Протоколи, Звіти, Кошториси"),
    ] = None,
) -> list[Document]:
    return await get_documents_list(db, category=category)


@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    responses={401: {"description": "Необхідна авторизація"}},
)
async def create_document_item(
    payload: DocumentCreate,
    db: DbSession,
    _current_user: CurrentUser,
) -> Document:
    return await create_document(db, payload)


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"description": "Необхідна авторизація"},
        404: {"description": "Документ не знайдено"},
    },
)
async def delete_document_item(
    id: int,
    db: DbSession,
    _current_user: CurrentUser,
) -> None:
    deleted = await delete_document(db, id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Документ не знайдено",
        )