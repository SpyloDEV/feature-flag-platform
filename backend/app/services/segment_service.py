from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.feature_flag import Segment
from app.repositories.feature_flags import FeatureFlagRepository
from app.services.audit_log_service import AuditLogService
from app.services.permissions import WRITE_ROLES, PermissionService


class SegmentService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)
        self.permissions = PermissionService(session)
        self.audit_logs = AuditLogService(session)

    async def create(self, *, user_id: str, data: dict) -> Segment:
        project = await self.repository.get_project_for_user(
            data["project_id"], user_id
        )
        if project is None:
            raise NotFoundError("Project not found.")
        await self.permissions.require_project_role(
            project_id=project.id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        for segment in await self.repository.list_segments(project_id=project.id):
            if segment.key == data["key"]:
                raise ConflictError("Segment key already exists in this project.")
        segment = await self.repository.create_segment(data)
        await self.audit_logs.record(
            action="segment_created",
            organization_id=project.organization_id,
            project_id=project.id,
            actor_id=user_id,
            target_type="segment",
            target_id=segment.id,
        )
        return segment

    async def list(
        self, *, user_id: str, project_id: str | None = None
    ) -> list[Segment]:
        if project_id:
            project = await self.repository.get_project_for_user(project_id, user_id)
            if project is None:
                raise NotFoundError("Project not found.")
            return list(await self.repository.list_segments(project_id=project_id))
        segments: list[Segment] = []
        for project in await self.repository.list_projects(user_id=user_id):
            segments.extend(await self.repository.list_segments(project_id=project.id))
        return segments

    async def get(self, *, segment_id: str, user_id: str) -> Segment:
        segment = await self.repository.get_segment(segment_id)
        if segment is None:
            raise NotFoundError("Segment not found.")
        if (
            await self.repository.get_project_for_user(segment.project_id, user_id)
            is None
        ):
            raise NotFoundError("Segment not found.")
        return segment

    async def update(self, *, segment_id: str, user_id: str, data: dict) -> Segment:
        segment = await self.get(segment_id=segment_id, user_id=user_id)
        await self.permissions.require_project_role(
            project_id=segment.project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        for key, value in data.items():
            if value is not None:
                setattr(segment, key, value)
        return segment
