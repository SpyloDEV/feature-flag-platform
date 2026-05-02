from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.enums import FlagStatus
from app.models.feature_flag import FeatureFlag
from app.repositories.feature_flags import FeatureFlagRepository
from app.services.audit_log_service import AuditLogService
from app.services.permissions import WRITE_ROLES, PermissionService


class FlagService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)
        self.permissions = PermissionService(session)
        self.audit_logs = AuditLogService(session)

    async def create(self, *, user_id: str, data: dict) -> FeatureFlag:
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
        if await self.repository.get_flag_by_key(
            project_id=project.id, key=data["key"]
        ):
            raise ConflictError("Feature flag key already exists in this project.")
        flag = await self.repository.create_flag({**data, "created_by": user_id})
        await self.audit_logs.record(
            action="flag_created",
            organization_id=project.organization_id,
            project_id=project.id,
            actor_id=user_id,
            target_type="flag",
            target_id=flag.id,
        )
        return flag

    async def list(
        self, *, user_id: str, project_id: str | None = None
    ) -> list[FeatureFlag]:
        if project_id:
            project = await self.repository.get_project_for_user(project_id, user_id)
            if project is None:
                raise NotFoundError("Project not found.")
            return list(await self.repository.list_flags(project_id=project_id))
        projects = await self.repository.list_projects(user_id=user_id)
        flags: list[FeatureFlag] = []
        for project in projects:
            flags.extend(await self.repository.list_flags(project_id=project.id))
        return flags

    async def get(self, *, flag_id: str, user_id: str) -> FeatureFlag:
        flag = await self.repository.get_flag(flag_id)
        if flag is None:
            raise NotFoundError("Feature flag not found.")
        if await self.repository.get_project_for_user(flag.project_id, user_id) is None:
            raise NotFoundError("Feature flag not found.")
        return flag

    async def update(self, *, flag_id: str, user_id: str, data: dict) -> FeatureFlag:
        flag = await self.get(flag_id=flag_id, user_id=user_id)
        await self.permissions.require_project_role(
            project_id=flag.project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        for key, value in data.items():
            if value is not None:
                setattr(flag, key, value)
        project = await self.repository.get_project(flag.project_id)
        await self.audit_logs.record(
            action="flag_updated",
            organization_id=project.organization_id if project else None,
            project_id=flag.project_id,
            actor_id=user_id,
            target_type="flag",
            target_id=flag.id,
        )
        return flag

    async def archive(self, *, flag_id: str, user_id: str) -> FeatureFlag:
        flag = await self.update(
            flag_id=flag_id,
            user_id=user_id,
            data={"status": FlagStatus.ARCHIVED},
        )
        project = await self.repository.get_project(flag.project_id)
        await self.audit_logs.record(
            action="flag_archived",
            organization_id=project.organization_id if project else None,
            project_id=flag.project_id,
            actor_id=user_id,
            target_type="flag",
            target_id=flag.id,
        )
        return flag
