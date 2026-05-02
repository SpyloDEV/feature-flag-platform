from enum import StrEnum


def enum_values(enum_cls):
    return [item.value for item in enum_cls]


class ProjectRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"


class UserRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"


class ApiKeyStatus(StrEnum):
    ACTIVE = "active"
    REVOKED = "revoked"


class LogLevel(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class EnvironmentName(StrEnum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class FlagType(StrEnum):
    BOOLEAN = "boolean"
    STRING = "string"
    NUMBER = "number"
    JSON = "json"


class FlagStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class RuleType(StrEnum):
    ALL_USERS = "all_users"
    USER_TARGETING = "user_targeting"
    SEGMENT_TARGETING = "segment_targeting"
    PERCENTAGE_ROLLOUT = "percentage_rollout"
    ATTRIBUTE_MATCH = "attribute_match"
    KILL_SWITCH = "kill_switch"


class PolicySeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    BLOCKER = "blocker"


class PolicyStatus(StrEnum):
    PASSED = "passed"
    WARNING = "warning"
    FAILED = "failed"
