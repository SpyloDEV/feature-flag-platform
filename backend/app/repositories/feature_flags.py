from collections.abc import Sequence

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import ApiKey
from app.models.audit_log import AuditLog
from app.models.enums import ApiKeyStatus, FlagStatus
from app.models.feature_flag import (
    Environment,
    EvaluationEvent,
    FeatureFlag,
    FlagRule,
    Segment,
)
from app.models.workspace import Organization, Project, ProjectMember


class FeatureFlagRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_organization(self, organization_id: str) -> Organization | None:
        return await self.session.get(Organization, organization_id)

    async def list_organizations(self, user_id: str) -> Sequence[Organization]:
        result = await self.session.execute(
            select(Organization).where(Organization.created_by == user_id)
        )
        return result.scalars().all()

    async def create_organization(self, data: dict) -> Organization:
        organization = Organization(**data)
        self.session.add(organization)
        await self.session.flush()
        return organization

    async def get_project(self, project_id: str) -> Project | None:
        return await self.session.get(Project, project_id)

    async def get_project_for_user(
        self, project_id: str, user_id: str
    ) -> Project | None:
        result = await self.session.execute(
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(Project.id == project_id, ProjectMember.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list_projects(self, user_id: str) -> Sequence[Project]:
        result = await self.session.execute(
            select(Project)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(ProjectMember.user_id == user_id)
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()

    async def create_project(self, data: dict) -> Project:
        project = Project(**data)
        self.session.add(project)
        await self.session.flush()
        return project

    async def create_project_member(self, data: dict) -> ProjectMember:
        member = ProjectMember(**data)
        self.session.add(member)
        await self.session.flush()
        return member

    async def get_project_member(
        self, *, project_id: str, user_id: str
    ) -> ProjectMember | None:
        result = await self.session.execute(
            select(ProjectMember).where(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_environment(self, environment_id: str) -> Environment | None:
        return await self.session.get(Environment, environment_id)

    async def get_environment_by_key(
        self, *, project_id: str, key: str
    ) -> Environment | None:
        result = await self.session.execute(
            select(Environment).where(
                Environment.project_id == project_id,
                Environment.key == key,
            )
        )
        return result.scalar_one_or_none()

    async def list_environments(self, project_id: str) -> Sequence[Environment]:
        result = await self.session.execute(
            select(Environment)
            .where(Environment.project_id == project_id)
            .order_by(Environment.created_at.asc())
        )
        return result.scalars().all()

    async def create_environment(self, data: dict) -> Environment:
        environment = Environment(**data)
        self.session.add(environment)
        await self.session.flush()
        return environment

    async def get_flag(self, flag_id: str) -> FeatureFlag | None:
        return await self.session.get(FeatureFlag, flag_id)

    async def get_flag_by_key(self, *, project_id: str, key: str) -> FeatureFlag | None:
        result = await self.session.execute(
            select(FeatureFlag).where(
                FeatureFlag.project_id == project_id,
                FeatureFlag.key == key,
            )
        )
        return result.scalar_one_or_none()

    async def list_flags(self, project_id: str | None = None) -> Sequence[FeatureFlag]:
        query: Select[tuple[FeatureFlag]] = select(FeatureFlag).order_by(
            FeatureFlag.updated_at.desc()
        )
        if project_id:
            query = query.where(FeatureFlag.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def create_flag(self, data: dict) -> FeatureFlag:
        flag = FeatureFlag(**data)
        self.session.add(flag)
        await self.session.flush()
        return flag

    async def get_rule(self, rule_id: str) -> FlagRule | None:
        return await self.session.get(FlagRule, rule_id)

    async def list_rules(
        self, *, flag_id: str, environment_id: str | None = None
    ) -> Sequence[FlagRule]:
        query = select(FlagRule).where(FlagRule.flag_id == flag_id)
        if environment_id:
            query = query.where(FlagRule.environment_id == environment_id)
        result = await self.session.execute(query.order_by(FlagRule.priority.asc()))
        return result.scalars().all()

    async def create_rule(self, data: dict) -> FlagRule:
        rule = FlagRule(**data)
        self.session.add(rule)
        await self.session.flush()
        return rule

    async def get_segment(self, segment_id: str) -> Segment | None:
        return await self.session.get(Segment, segment_id)

    async def list_segments(self, project_id: str | None = None) -> Sequence[Segment]:
        query = select(Segment).order_by(Segment.created_at.desc())
        if project_id:
            query = query.where(Segment.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def create_segment(self, data: dict) -> Segment:
        segment = Segment(**data)
        self.session.add(segment)
        await self.session.flush()
        return segment

    async def create_api_key(self, data: dict) -> ApiKey:
        api_key = ApiKey(**data)
        self.session.add(api_key)
        await self.session.flush()
        return api_key

    async def get_api_key_by_hash(self, key_hash: str) -> ApiKey | None:
        result = await self.session.execute(
            select(ApiKey).where(
                ApiKey.key_hash == key_hash,
                ApiKey.status == ApiKeyStatus.ACTIVE,
            )
        )
        return result.scalar_one_or_none()

    async def get_api_key(self, api_key_id: str) -> ApiKey | None:
        return await self.session.get(ApiKey, api_key_id)

    async def list_api_keys(self, project_id: str | None = None) -> Sequence[ApiKey]:
        query = select(ApiKey).order_by(ApiKey.created_at.desc())
        if project_id:
            query = query.where(ApiKey.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def record_evaluation(self, data: dict) -> EvaluationEvent:
        event = EvaluationEvent(**data)
        self.session.add(event)
        await self.session.flush()
        return event

    async def create_audit_log(self, data: dict) -> AuditLog:
        audit_log = AuditLog(**data)
        self.session.add(audit_log)
        await self.session.flush()
        return audit_log

    async def list_audit_logs(
        self, *, project_id: str | None = None, limit: int = 100
    ) -> Sequence[AuditLog]:
        query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
        if project_id:
            query = query.where(AuditLog.project_id == project_id)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def analytics_overview(self, project_id: str | None = None) -> dict:
        flag_query = select(func.count()).select_from(FeatureFlag)
        active_query = (
            select(func.count())
            .select_from(FeatureFlag)
            .where(FeatureFlag.status == FlagStatus.ACTIVE)
        )
        segment_query = select(func.count()).select_from(Segment)
        event_query = select(func.count()).select_from(EvaluationEvent)
        enabled_query = (
            select(func.count())
            .select_from(EvaluationEvent)
            .where(EvaluationEvent.enabled.is_(True))
        )
        latency_query = select(func.coalesce(func.avg(EvaluationEvent.latency_ms), 0))
        if project_id:
            flag_query = flag_query.where(FeatureFlag.project_id == project_id)
            active_query = active_query.where(FeatureFlag.project_id == project_id)
            segment_query = segment_query.where(Segment.project_id == project_id)
            event_query = event_query.where(EvaluationEvent.project_id == project_id)
            enabled_query = enabled_query.where(
                EvaluationEvent.project_id == project_id
            )
            latency_query = latency_query.where(
                EvaluationEvent.project_id == project_id
            )
        total_flags = await self.session.scalar(flag_query) or 0
        active_flags = await self.session.scalar(active_query) or 0
        total_segments = await self.session.scalar(segment_query) or 0
        total_evaluations = await self.session.scalar(event_query) or 0
        enabled_evaluations = await self.session.scalar(enabled_query) or 0
        average_latency_ms = await self.session.scalar(latency_query) or 0
        return {
            "total_flags": total_flags,
            "active_flags": active_flags,
            "total_segments": total_segments,
            "total_evaluations": total_evaluations,
            "enabled_evaluations": enabled_evaluations,
            "disabled_evaluations": total_evaluations - enabled_evaluations,
            "average_latency_ms": round(float(average_latency_ms), 2),
        }
