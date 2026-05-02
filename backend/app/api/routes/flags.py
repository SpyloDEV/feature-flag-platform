from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.flag import FlagCreate, FlagRead, FlagUpdate
from app.services.flag_service import FlagService

router = APIRouter(prefix="/flags", tags=["Feature Flags"])


@router.post("", response_model=FlagRead, status_code=status.HTTP_201_CREATED)
async def create_flag(
    payload: FlagCreate,
    session: DbSession,
    user: CurrentUser,
) -> FlagRead:
    flag = await FlagService(session).create(user_id=user.id, data=payload.model_dump())
    await session.commit()
    await session.refresh(flag)
    return flag


@router.get("", response_model=list[FlagRead])
async def list_flags(
    session: DbSession,
    user: CurrentUser,
    project_id: str | None = Query(default=None),
) -> list[FlagRead]:
    return await FlagService(session).list(user_id=user.id, project_id=project_id)


@router.get("/{flag_id}", response_model=FlagRead)
async def get_flag(flag_id: str, session: DbSession, user: CurrentUser) -> FlagRead:
    return await FlagService(session).get(flag_id=flag_id, user_id=user.id)


@router.patch("/{flag_id}", response_model=FlagRead)
async def update_flag(
    flag_id: str,
    payload: FlagUpdate,
    session: DbSession,
    user: CurrentUser,
) -> FlagRead:
    flag = await FlagService(session).update(
        flag_id=flag_id,
        user_id=user.id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(flag)
    return flag


@router.delete("/{flag_id}", response_model=FlagRead)
async def delete_flag(flag_id: str, session: DbSession, user: CurrentUser) -> FlagRead:
    flag = await FlagService(session).archive(flag_id=flag_id, user_id=user.id)
    await session.commit()
    await session.refresh(flag)
    return flag


@router.post("/{flag_id}/archive", response_model=FlagRead)
async def archive_flag(flag_id: str, session: DbSession, user: CurrentUser) -> FlagRead:
    flag = await FlagService(session).archive(flag_id=flag_id, user_id=user.id)
    await session.commit()
    await session.refresh(flag)
    return flag
