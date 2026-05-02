from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.feature_flag import FlagRule
from app.repositories.feature_flags import FeatureFlagRepository
from app.services.audit_log_service import AuditLogService
from app.services.permissions import WRITE_ROLES, PermissionService
from app.services.policy_service import PolicyService


class RuleService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)
        self.permissions = PermissionService(session)
        self.audit_logs = AuditLogService(session)
        self.policies = PolicyService()

    async def create(self, *, flag_id: str, user_id: str, data: dict) -> FlagRule:
        flag = await self.repository.get_flag(flag_id)
        environment = await self.repository.get_environment(data["environment_id"])
        if (
            flag is None
            or environment is None
            or flag.project_id != environment.project_id
        ):
            raise NotFoundError("Flag or environment not found.")
        role = await self.permissions.require_project_role(
            project_id=flag.project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        self.policies.assert_rollout_allowed(
            environment=environment,
            role=role,
            rule_type=data["rule_type"],
            rollout_percentage=data.get("rollout_percentage"),
        )
        rule = await self.repository.create_rule({"flag_id": flag_id, **data})
        project = await self.repository.get_project(flag.project_id)
        await self.audit_logs.record(
            action="rule_created",
            organization_id=project.organization_id if project else None,
            project_id=flag.project_id,
            actor_id=user_id,
            target_type="rule",
            target_id=rule.id,
            metadata={"rule_type": rule.rule_type},
        )
        return rule

    async def list(self, *, flag_id: str, user_id: str) -> list[FlagRule]:
        flag = await self.repository.get_flag(flag_id)
        if flag is None:
            raise NotFoundError("Feature flag not found.")
        if await self.repository.get_project_for_user(flag.project_id, user_id) is None:
            raise NotFoundError("Feature flag not found.")
        return list(await self.repository.list_rules(flag_id=flag_id))

    async def update(self, *, rule_id: str, user_id: str, data: dict) -> FlagRule:
        rule = await self.repository.get_rule(rule_id)
        if rule is None:
            raise NotFoundError("Rule not found.")
        flag = await self.repository.get_flag(rule.flag_id)
        if flag is None:
            raise NotFoundError("Feature flag not found.")
        await self.permissions.require_project_role(
            project_id=flag.project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        for key, value in data.items():
            if value is not None:
                setattr(rule, key, value)
        return rule

    async def delete(self, *, rule_id: str, user_id: str) -> None:
        rule = await self.repository.get_rule(rule_id)
        if rule is None:
            raise NotFoundError("Rule not found.")
        flag = await self.repository.get_flag(rule.flag_id)
        if flag is None:
            raise NotFoundError("Feature flag not found.")
        await self.permissions.require_project_role(
            project_id=flag.project_id,
            user_id=user_id,
            allowed_roles=WRITE_ROLES,
        )
        await self.repository.session.delete(rule)
