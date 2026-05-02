from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DbSession
from app.schemas.common import Message
from app.schemas.flag import RuleCreate, RuleRead, RuleUpdate
from app.services.rule_service import RuleService

router = APIRouter(tags=["Rules"])


@router.post(
    "/flags/{flag_id}/rules",
    response_model=RuleRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_rule(
    flag_id: str,
    payload: RuleCreate,
    session: DbSession,
    user: CurrentUser,
) -> RuleRead:
    rule = await RuleService(session).create(
        flag_id=flag_id,
        user_id=user.id,
        data=payload.model_dump(),
    )
    await session.commit()
    await session.refresh(rule)
    return rule


@router.get("/flags/{flag_id}/rules", response_model=list[RuleRead])
async def list_rules(
    flag_id: str,
    session: DbSession,
    user: CurrentUser,
) -> list[RuleRead]:
    return await RuleService(session).list(flag_id=flag_id, user_id=user.id)


@router.patch("/rules/{rule_id}", response_model=RuleRead)
async def update_rule(
    rule_id: str,
    payload: RuleUpdate,
    session: DbSession,
    user: CurrentUser,
) -> RuleRead:
    rule = await RuleService(session).update(
        rule_id=rule_id,
        user_id=user.id,
        data=payload.model_dump(exclude_unset=True),
    )
    await session.commit()
    await session.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}", response_model=Message)
async def delete_rule(rule_id: str, session: DbSession, user: CurrentUser) -> Message:
    await RuleService(session).delete(rule_id=rule_id, user_id=user.id)
    await session.commit()
    return Message(message="Rule deleted.")
