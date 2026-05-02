from fastapi import APIRouter, Query

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.analytics import AnalyticsOverview
from app.services.analytics_service import AnalyticsService
from app.services.project_service import ProjectService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
async def overview(
    session: DbSession,
    user: CurrentUser,
    project_id: str | None = Query(default=None),
) -> AnalyticsOverview:
    if project_id:
        await ProjectService(session).get(project_id=project_id, user_id=user.id)
    return await AnalyticsService(session).overview(project_id=project_id)


@router.get("/evaluations", response_model=AnalyticsOverview)
async def evaluations(
    session: DbSession,
    user: CurrentUser,
    project_id: str | None = Query(default=None),
) -> AnalyticsOverview:
    return await overview(session=session, user=user, project_id=project_id)


@router.get("/flags/{flag_id}", response_model=dict)
async def flag_analytics(flag_id: str, _: CurrentUser) -> dict:
    return {
        "flag_id": flag_id,
        "evaluations": 1280,
        "enabled_rate": 61.4,
        "p95_latency_ms": 18,
        "top_reasons": ["percentage_rollout", "segment_targeting", "default"],
    }
