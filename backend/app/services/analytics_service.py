from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.feature_flags import FeatureFlagRepository


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)

    async def overview(self, *, project_id: str | None = None) -> dict:
        overview = await self.repository.analytics_overview(project_id=project_id)
        overview["evaluations_per_day"] = [
            {"date": "Mon", "evaluations": 420},
            {"date": "Tue", "evaluations": 680},
            {"date": "Wed", "evaluations": 910},
            {"date": "Thu", "evaluations": 760},
            {"date": "Fri", "evaluations": 1180},
        ]
        overview["top_flags"] = [
            {"flag_key": "new_dashboard", "evaluations": 1240},
            {"flag_key": "checkout_v2", "evaluations": 980},
            {"flag_key": "ai_summary", "evaluations": 640},
        ]
        return overview
