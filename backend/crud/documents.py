from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.document import Document, DocumentCategory
from schemas.document import DocumentCreate


async def get_documents_list(
    db: AsyncSession,
    category: DocumentCategory | None = None,
    *,
    skip: int = 0,
    limit: int = 100,
) -> list[Document]:
    stmt = (
        select(Document)
        .order_by(
            Document.published_at.desc(),
            Document.id.desc(),
        )
        .offset(skip)
        .limit(limit)
    )
    if category is not None:
        stmt = stmt.where(Document.category == category.value)
    result = await db.scalars(stmt)
    return list(result.all())


async def create_document(db: AsyncSession, payload: DocumentCreate) -> Document:
    document = Document(
        title=payload.title,
        category=payload.category.value,
        file_url=payload.file_url,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


async def delete_document(db: AsyncSession, document_id: int) -> bool:
    document = await db.get(Document, document_id)
    if document is None:
        return False
    await db.delete(document)
    await db.commit()
    return True
