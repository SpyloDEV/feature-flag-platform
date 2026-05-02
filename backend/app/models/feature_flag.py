from sqlalchemy import (
    JSON,
    Boolean,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import (
    EnvironmentName,
    FlagStatus,
    FlagType,
    RuleType,
    enum_values,
)


class Environment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "environments"
    __table_args__ = (UniqueConstraint("project_id", "key", name="uq_environment_key"),)

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
    )
    name: Mapped[EnvironmentName] = mapped_column(
        Enum(EnvironmentName, values_callable=enum_values, native_enum=False),
        nullable=False,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(120), index=True)
    description: Mapped[str | None] = mapped_column(String(500))
    is_production: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class FeatureFlag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "feature_flags"
    __table_args__ = (
        UniqueConstraint("project_id", "key", name="uq_feature_flag_key"),
    )

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
    )
    key: Mapped[str] = mapped_column(String(180), index=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    flag_type: Mapped[FlagType] = mapped_column(
        Enum(FlagType, values_callable=enum_values, native_enum=False),
        nullable=False,
        index=True,
    )
    status: Mapped[FlagStatus] = mapped_column(
        Enum(FlagStatus, values_callable=enum_values, native_enum=False),
        default=FlagStatus.ACTIVE,
        nullable=False,
        index=True,
    )
    default_value: Mapped[dict | str | int | float | bool | None] = mapped_column(JSON)
    created_by: Mapped[str | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        index=True,
    )


class Segment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "segments"
    __table_args__ = (UniqueConstraint("project_id", "key", name="uq_segment_key"),)

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
    )
    key: Mapped[str] = mapped_column(String(180), index=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    description: Mapped[str | None] = mapped_column(Text)
    conditions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class FlagRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "flag_rules"

    flag_id: Mapped[str] = mapped_column(
        ForeignKey("feature_flags.id", ondelete="CASCADE"),
        index=True,
    )
    environment_id: Mapped[str] = mapped_column(
        ForeignKey("environments.id", ondelete="CASCADE"),
        index=True,
    )
    segment_id: Mapped[str | None] = mapped_column(
        ForeignKey("segments.id", ondelete="SET NULL"),
        index=True,
    )
    rule_type: Mapped[RuleType] = mapped_column(
        Enum(RuleType, values_callable=enum_values, native_enum=False),
        nullable=False,
        index=True,
    )
    conditions: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    rollout_percentage: Mapped[int | None] = mapped_column(Integer)
    enabled_value: Mapped[dict | str | int | float | bool | None] = mapped_column(JSON)
    priority: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class FlagVariant(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "flag_variants"
    __table_args__ = (UniqueConstraint("flag_id", "key", name="uq_flag_variant_key"),)

    flag_id: Mapped[str] = mapped_column(
        ForeignKey("feature_flags.id", ondelete="CASCADE"),
        index=True,
    )
    key: Mapped[str] = mapped_column(String(120), index=True)
    name: Mapped[str] = mapped_column(String(180))
    value: Mapped[dict | str | int | float | bool | None] = mapped_column(JSON)
    rollout_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class EvaluationEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "evaluation_events"

    project_id: Mapped[str] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"),
        index=True,
    )
    environment_id: Mapped[str] = mapped_column(
        ForeignKey("environments.id", ondelete="CASCADE"),
        index=True,
    )
    flag_id: Mapped[str | None] = mapped_column(
        ForeignKey("feature_flags.id", ondelete="SET NULL"),
        index=True,
    )
    api_key_id: Mapped[str | None] = mapped_column(
        ForeignKey("api_keys.id", ondelete="SET NULL"),
        index=True,
    )
    user_key: Mapped[str] = mapped_column(String(240), index=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False)
    value: Mapped[dict | str | int | float | bool | None] = mapped_column(JSON)
    reason: Mapped[str] = mapped_column(String(120), index=True)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
