from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.common import Message
from app.schemas.flag import SegmentCreate, SegmentRead, SegmentUpdate
from app.services.segment_service import SegmentService

router = APIRouter(prefix="/segments", tags=["Segments"])


@router.post("", response_model=SegmentRead, status_code=status.HTTP_201_CREATED)
async def create_segment(
    payload: SegmentCreate,
    session: DbSession,
    user: CurrentUser,
) -> SegmentRead:
    segment = await SegmentService(session).create(
        user_id=user.id,
        data=payload.model_dump(),
    )
    await session.commit()
    await session.refresh(segment)
    return segment


@router.get("", response_model=list[SegmentRead])
async def list_segments(
    session: DbSession,
    user: CurrentUser,
    project_id: str | None = Query(default=None),
) -> list[SegmentRead]:
    return await SegmentService(session).list(user_id=user.id, project_id=project_id)


@router.get("/{segment_id}", response_model=SegmentRead)
async def get_segment(
    segment_id: str,
    session: DbSession,
    user: CurrentUser,
) -> SegmentRead:
    return await SegmentService(session).get(segment_id=segment_id, user_id=user.id)


@router.patch("/{segment_id}", response_model=SegmentRead)
async def update_segment(
    segment_id: str,
    payload: SegmentUpdate,
    session: DbSession,
    user: CurrentUser,
) -> SegmentRead:
    segment = await SegmentService(session).update(
        segment_id=segment_id,
        user_id=user.id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(segment)
    return segment


@router.delete("/{segment_id}", response_model=Message)
async def delete_segment(
    segment_id: str,
    session: DbSession,
    user: CurrentUser,
) -> Message:
    segment = await SegmentService(session).get(segment_id=segment_id, user_id=user.id)
    await session.delete(segment)
    await session.commit()
    return Message(message="Segment deleted.")
