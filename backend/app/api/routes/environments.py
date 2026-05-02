from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.environment import EnvironmentCreate, EnvironmentRead
from app.services.environment_service import EnvironmentService

router = APIRouter(prefix="/projects/{project_id}/environments", tags=["Environments"])


@router.post("", response_model=EnvironmentRead, status_code=status.HTTP_201_CREATED)
async def create_environment(
    project_id: str,
    payload: EnvironmentCreate,
    session: DbSession,
    user: CurrentUser,
) -> EnvironmentRead:
    environment = await EnvironmentService(session).create(
        project_id=project_id,
        user_id=user.id,
        data=payload.model_dump(),
    )
    await session.commit()
    await session.refresh(environment)
    return environment


@router.get("", response_model=list[EnvironmentRead])
async def list_environments(
    project_id: str,
    session: DbSession,
    user: CurrentUser,
) -> list[EnvironmentRead]:
    return await EnvironmentService(session).list(
        project_id=project_id, user_id=user.id
    )
