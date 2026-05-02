from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.models.enums import FlagStatus, FlagType, RuleType


class FlagCreate(BaseModel):
    project_id: str
    key: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=180)
    description: str | None = None
    flag_type: FlagType = FlagType.BOOLEAN
    default_value: Any = False


class FlagUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = None
    status: FlagStatus | None = None
    default_value: Any | None = None


class FlagRead(BaseModel):
    id: str
    project_id: str
    key: str
    name: str
    description: str | None
    flag_type: FlagType
    status: FlagStatus
    default_value: Any
    created_by: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RuleCreate(BaseModel):
    environment_id: str
    rule_type: RuleType
    conditions: dict[str, Any] = Field(default_factory=dict)
    rollout_percentage: int | None = Field(default=None, ge=0, le=100)
    enabled_value: Any = True
    priority: int = Field(default=100, ge=0, le=10000)
    is_active: bool = True
    segment_id: str | None = None


class RuleUpdate(BaseModel):
    conditions: dict[str, Any] | None = None
    rollout_percentage: int | None = Field(default=None, ge=0, le=100)
    enabled_value: Any | None = None
    priority: int | None = Field(default=None, ge=0, le=10000)
    is_active: bool | None = None
    segment_id: str | None = None


class RuleRead(BaseModel):
    id: str
    flag_id: str
    environment_id: str
    segment_id: str | None
    rule_type: RuleType
    conditions: dict[str, Any]
    rollout_percentage: int | None
    enabled_value: Any
    priority: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SegmentCreate(BaseModel):
    project_id: str
    key: str = Field(min_length=2, max_length=120, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=2, max_length=180)
    description: str | None = None
    conditions: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True


class SegmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = None
    conditions: dict[str, Any] | None = None
    is_active: bool | None = None


class SegmentRead(BaseModel):
    id: str
    project_id: str
    key: str
    name: str
    description: str | None
    conditions: dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserContext(BaseModel):
    id: str = Field(min_length=1)
    email: str | None = None
    country: str | None = None
    plan: str | None = None
    account_id: str | None = None
    custom: dict[str, Any] = Field(default_factory=dict)


class EvaluationRequest(BaseModel):
    flag_key: str
    environment_key: str
    user: UserContext
    default_value: Any | None = None


class EvaluationResponse(BaseModel):
    flag_key: str
    enabled: bool
    value: Any
    reason: str
    variant: str
    latency_ms: int


class BatchEvaluationRequest(BaseModel):
    environment_key: str
    user: UserContext
    flag_keys: list[str] = Field(min_length=1, max_length=50)

    @field_validator("flag_keys")
    @classmethod
    def dedupe_flag_keys(cls, value: list[str]) -> list[str]:
        return list(dict.fromkeys(value))


class BatchEvaluationResponse(BaseModel):
    results: list[EvaluationResponse]
