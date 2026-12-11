from typing import Annotated

from fastapi import Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from models.user import User
from routers.auth import get_current_user
from schemas.common import PG_INT32_MAX

DbSession = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
PositiveInt32Path = Annotated[int, Path(ge=1, le=PG_INT32_MAX)]
SkipQuery = Annotated[int, Query(ge=0, le=PG_INT32_MAX)]
LimitQuery = Annotated[int, Query(ge=1, le=200)]
