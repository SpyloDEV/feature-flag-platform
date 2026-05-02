from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.models.feature_flag import Environment
from app.repositories.feature_flags import FeatureFlagRepository
from app.services.audit_log_service import AuditLogService
from app.services.permissions import WRITE_ROLES, PermissionService


class EnvironmentService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)
        self.permissions = PermissionService(session)
        self.audit_logs = AuditLogService(session)

    async def create(self, *, project_id: str, user_id: str, data: dict) -> Environment:
        project = await self.repository.get_project_for_user(project_id, user_id)
        if project is None:
            raise NotFoundError("Project not found.")
        await self.permissions.require_project_role(
            project_id=project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        if await self.repository.get_environment_by_key(
            project_id=project_id, key=data["key"]
        ):
            raise ConflictError("Environment key already exists.")
        environment = await self.repository.create_environment(
            {"project_id": project_id, **data}
        )
        await self.audit_logs.record(
            action="environment_created",
            organization_id=project.organization_id,
            project_id=project_id,
            actor_id=user_id,
            target_type="environment",
            target_id=environment.id,
        )
        return environment

    async def list(self, *, project_id: str, user_id: str) -> list[Environment]:
        project = await self.repository.get_project_for_user(project_id, user_id)
        if project is None:
            raise NotFoundError("Project not found.")
        return list(await self.repository.list_environments(project_id=project_id))
