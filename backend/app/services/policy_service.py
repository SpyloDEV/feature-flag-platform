from app.core.exceptions import PermissionDeniedError, ValidationAppError
from app.models.enums import ProjectRole, RuleType
from app.models.feature_flag import Environment


class PolicyService:
    def assert_rollout_allowed(
        self,
        *,
        environment: Environment,
        role: ProjectRole,
        rule_type: RuleType,
        rollout_percentage: int | None,
    ) -> None:
        if rollout_percentage is not None and not 0 <= rollout_percentage <= 100:
            raise ValidationAppError("Rollout percentage must be between 0 and 100.")
        if (
            environment.is_production
            and rule_type == RuleType.PERCENTAGE_ROLLOUT
            and rollout_percentage is not None
            and rollout_percentage > 50
            and role not in {ProjectRole.OWNER, ProjectRole.ADMIN}
        ):
            raise PermissionDeniedError(
                "Production rollouts above 50% require owner or admin approval."
            )
