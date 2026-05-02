import asyncio

from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models.api_key import ApiKey
from app.models.audit_log import AuditLog
from app.models.enums import (
    ApiKeyStatus,
    EnvironmentName,
    FlagStatus,
    FlagType,
    ProjectRole,
    RuleType,
    UserRole,
)
from app.models.feature_flag import (
    Environment,
    EvaluationEvent,
    FeatureFlag,
    FlagRule,
    Segment,
)
from app.models.user import User
from app.models.workspace import Organization, Project, ProjectMember
from app.services.api_key_service import hash_api_key


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        user = User(
            email="platform@example.com",
            full_name="Feature Platform Owner",
            hashed_password=hash_password("SecurePass123!"),
            role=UserRole.OWNER,
        )
        session.add(user)
        await session.flush()

        organization = Organization(
            name="SpyloDEV Product Engineering",
            slug="spylodev-product-engineering",
            created_by=user.id,
        )
        session.add(organization)
        await session.flush()

        project = Project(
            organization_id=organization.id,
            name="Growth Platform",
            key="growth-platform",
            description="Feature flags and experiments for product growth.",
        )
        session.add(project)
        await session.flush()
        session.add(
            ProjectMember(
                project_id=project.id, user_id=user.id, role=ProjectRole.OWNER
            )
        )

        environments = []
        for name in (
            EnvironmentName.DEVELOPMENT,
            EnvironmentName.STAGING,
            EnvironmentName.PRODUCTION,
        ):
            environment = Environment(
                project_id=project.id,
                name=name,
                key=name.value,
                description=f"{name.value.title()} rollout environment.",
                is_production=name == EnvironmentName.PRODUCTION,
            )
            session.add(environment)
            environments.append(environment)
        await session.flush()
        production = next(env for env in environments if env.key == "production")

        flags = [
            ("new_dashboard", "New Dashboard", False),
            ("ai_summary", "AI Summary", False),
            ("checkout_v2", "Checkout V2", False),
            ("beta_invites", "Beta Invites", True),
        ]
        flag_models: dict[str, FeatureFlag] = {}
        for key, name, default in flags:
            flag = FeatureFlag(
                project_id=project.id,
                key=key,
                name=name,
                description=f"Controlled rollout for {name.lower()}.",
                flag_type=FlagType.BOOLEAN,
                status=FlagStatus.ACTIVE,
                default_value=default,
                created_by=user.id,
            )
            session.add(flag)
            flag_models[key] = flag
        await session.flush()

        segments = [
            (
                "beta_users",
                "Beta Users",
                {"all": [{"attribute": "plan", "operator": "equals", "value": "beta"}]},
            ),
            (
                "germany_users",
                "Germany Users",
                {
                    "all": [
                        {"attribute": "country", "operator": "equals", "value": "DE"}
                    ]
                },
            ),
            (
                "pro_plan_users",
                "Pro Plan Users",
                {"all": [{"attribute": "plan", "operator": "equals", "value": "pro"}]},
            ),
        ]
        segment_models = {}
        for key, name, conditions in segments:
            segment = Segment(
                project_id=project.id,
                key=key,
                name=name,
                description=f"Reusable targeting segment for {name.lower()}.",
                conditions=conditions,
            )
            session.add(segment)
            segment_models[key] = segment
        await session.flush()

        session.add_all(
            [
                FlagRule(
                    flag_id=flag_models["new_dashboard"].id,
                    environment_id=production.id,
                    segment_id=segment_models["germany_users"].id,
                    rule_type=RuleType.SEGMENT_TARGETING,
                    enabled_value=True,
                    priority=10,
                ),
                FlagRule(
                    flag_id=flag_models["checkout_v2"].id,
                    environment_id=production.id,
                    rule_type=RuleType.PERCENTAGE_ROLLOUT,
                    rollout_percentage=25,
                    enabled_value=True,
                    priority=20,
                ),
            ]
        )

        api_secret = "sk_live_demo_feature_flag_key"
        api_key = ApiKey(
            project_id=project.id,
            environment_id=production.id,
            name="Production SDK",
            key_hash=hash_api_key(api_secret),
            key_prefix=api_secret[:12],
            scopes=["evaluate"],
            status=ApiKeyStatus.ACTIVE,
        )
        session.add(api_key)
        await session.flush()

        for index in range(12):
            session.add(
                EvaluationEvent(
                    project_id=project.id,
                    environment_id=production.id,
                    flag_id=flag_models["new_dashboard"].id,
                    api_key_id=api_key.id,
                    user_key=f"user_{index}",
                    enabled=index % 2 == 0,
                    value=index % 2 == 0,
                    reason="percentage_rollout",
                    latency_ms=8 + index,
                )
            )
        session.add_all(
            [
                AuditLog(
                    organization_id=organization.id,
                    project_id=project.id,
                    actor_id=user.id,
                    action="flag_created",
                    target_type="flag",
                    target_id=flag.id,
                    metadata_json={"seeded": True},
                )
                for flag in flag_models.values()
            ]
        )
        await session.commit()
        print("Seeded demo feature flag workspace.")
        print(f"Demo login: {user.email} / SecurePass123!")
        print(f"Demo API key: {api_secret}")


if __name__ == "__main__":
    asyncio.run(seed())
