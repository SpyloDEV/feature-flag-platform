from hashlib import sha256
from time import perf_counter
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.models.api_key import ApiKey
from app.models.enums import FlagStatus, RuleType
from app.models.feature_flag import FeatureFlag, FlagRule, Segment
from app.repositories.feature_flags import FeatureFlagRepository
from app.schemas.flag import EvaluationRequest, EvaluationResponse


class EvaluationService:
    def __init__(self, session: AsyncSession) -> None:
        self.repository = FeatureFlagRepository(session)

    async def evaluate(
        self, *, api_key: ApiKey, payload: EvaluationRequest
    ) -> EvaluationResponse:
        started = perf_counter()
        environment = await self.repository.get_environment_by_key(
            project_id=api_key.project_id,
            key=payload.environment_key,
        )
        if environment is None:
            raise NotFoundError("Environment not found.")
        if api_key.environment_id and api_key.environment_id != environment.id:
            raise PermissionDeniedError("API key is not scoped to this environment.")
        flag = await self.repository.get_flag_by_key(
            project_id=api_key.project_id,
            key=payload.flag_key,
        )
        if flag is None:
            response = self._fallback(payload, "flag_not_found", started)
            await self._record(
                api_key=api_key,
                environment_id=environment.id,
                flag=None,
                payload=payload,
                response=response,
            )
            return response
        if flag.status == FlagStatus.ARCHIVED:
            response = self._fallback(payload, "archived", started, flag=flag)
            await self._record(
                api_key=api_key,
                environment_id=environment.id,
                flag=flag,
                payload=payload,
                response=response,
            )
            return response
        rules = await self.repository.list_rules(
            flag_id=flag.id,
            environment_id=environment.id,
        )
        response = await self._evaluate_rules(
            flag=flag,
            rules=list(rules),
            payload=payload,
            started=started,
        )
        await self._record(
            api_key=api_key,
            environment_id=environment.id,
            flag=flag,
            payload=payload,
            response=response,
        )
        return response

    async def _evaluate_rules(
        self,
        *,
        flag: FeatureFlag,
        rules: list[FlagRule],
        payload: EvaluationRequest,
        started: float,
    ) -> EvaluationResponse:
        if flag.status == FlagStatus.INACTIVE:
            return self._fallback(payload, "inactive", started, flag=flag)
        for rule in rules:
            if not rule.is_active:
                continue
            if rule.rule_type == RuleType.KILL_SWITCH:
                return self._response(flag.key, False, False, "kill_switch", started)
            if rule.rule_type == RuleType.ALL_USERS:
                return self._matched(flag.key, rule, "all_users", started)
            if (
                rule.rule_type == RuleType.USER_TARGETING
                and self._matches_user_targeting(rule, payload)
            ):
                return self._matched(flag.key, rule, "user_targeting", started)
            if rule.rule_type == RuleType.ATTRIBUTE_MATCH and self._matches_conditions(
                rule.conditions, payload.user.model_dump()
            ):
                return self._matched(flag.key, rule, "attribute_match", started)
            if (
                rule.rule_type == RuleType.SEGMENT_TARGETING
                and await self._matches_segment(rule, payload)
            ):
                return self._matched(flag.key, rule, "segment_targeting", started)
            if rule.rule_type == RuleType.PERCENTAGE_ROLLOUT and self._in_rollout(
                payload.user.id, flag.key, rule.rollout_percentage or 0
            ):
                return self._matched(flag.key, rule, "percentage_rollout", started)
        return self._fallback(payload, "default", started, flag=flag)

    def _matched(
        self, flag_key: str, rule: FlagRule, reason: str, started: float
    ) -> EvaluationResponse:
        value = rule.enabled_value
        return self._response(flag_key, bool(value), value, reason, started)

    def _fallback(
        self,
        payload: EvaluationRequest,
        reason: str,
        started: float,
        flag: FeatureFlag | None = None,
    ) -> EvaluationResponse:
        value = flag.default_value if flag is not None else payload.default_value
        return self._response(payload.flag_key, bool(value), value, reason, started)

    def _response(
        self, flag_key: str, enabled: bool, value: Any, reason: str, started: float
    ) -> EvaluationResponse:
        return EvaluationResponse(
            flag_key=flag_key,
            enabled=enabled,
            value=value,
            reason=reason,
            variant="enabled" if enabled else "disabled",
            latency_ms=max(1, int((perf_counter() - started) * 1000)),
        )

    def _matches_user_targeting(
        self, rule: FlagRule, payload: EvaluationRequest
    ) -> bool:
        conditions = rule.conditions
        users = set(conditions.get("user_ids", []))
        emails = set(conditions.get("emails", []))
        return payload.user.id in users or (
            payload.user.email is not None and payload.user.email in emails
        )

    async def _matches_segment(
        self, rule: FlagRule, payload: EvaluationRequest
    ) -> bool:
        if rule.segment_id is None:
            return False
        segment = await self.repository.get_segment(rule.segment_id)
        return bool(
            segment and segment.is_active and self._segment_matches(segment, payload)
        )

    def _segment_matches(self, segment: Segment, payload: EvaluationRequest) -> bool:
        return self._matches_conditions(segment.conditions, payload.user.model_dump())

    def _matches_conditions(
        self, conditions: dict[str, Any], attributes: dict[str, Any]
    ) -> bool:
        custom = attributes.get("custom") or {}
        merged = {**attributes, **custom}
        for condition in conditions.get("all", []):
            key = condition.get("attribute")
            operator = condition.get("operator", "equals")
            expected = condition.get("value")
            actual = merged.get(key)
            if operator == "equals" and actual != expected:
                return False
            if operator == "in" and actual not in set(expected or []):
                return False
        return True

    def _in_rollout(self, user_key: str, flag_key: str, percentage: int) -> bool:
        if percentage <= 0:
            return False
        if percentage >= 100:
            return True
        digest = sha256(f"{user_key}:{flag_key}".encode()).hexdigest()
        bucket = int(digest[:8], 16) % 100
        return bucket < percentage

    async def _record(
        self,
        *,
        api_key: ApiKey,
        environment_id: str,
        flag: FeatureFlag | None,
        payload: EvaluationRequest,
        response: EvaluationResponse,
    ) -> None:
        await self.repository.record_evaluation(
            {
                "project_id": api_key.project_id,
                "environment_id": environment_id,
                "flag_id": flag.id if flag else None,
                "api_key_id": api_key.id,
                "user_key": payload.user.id,
                "enabled": response.enabled,
                "value": response.value,
                "reason": response.reason,
                "latency_ms": response.latency_ms,
            }
        )
