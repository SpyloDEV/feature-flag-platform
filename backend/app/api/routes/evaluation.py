from fastapi import APIRouter, Header

from app.api.dependencies import DbSession
from app.schemas.flag import (
    BatchEvaluationRequest,
    BatchEvaluationResponse,
    EvaluationRequest,
    EvaluationResponse,
)
from app.services.api_key_service import ApiKeyService
from app.services.evaluation_service import EvaluationService

router = APIRouter(tags=["Evaluation"])


@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_flag(
    payload: EvaluationRequest,
    session: DbSession,
    x_api_key: str = Header(alias="X-API-Key"),
) -> EvaluationResponse:
    api_key = await ApiKeyService(session).authenticate(x_api_key)
    response = await EvaluationService(session).evaluate(
        api_key=api_key, payload=payload
    )
    await session.commit()
    return response


@router.post("/batch-evaluate", response_model=BatchEvaluationResponse)
async def batch_evaluate(
    payload: BatchEvaluationRequest,
    session: DbSession,
    x_api_key: str = Header(alias="X-API-Key"),
) -> BatchEvaluationResponse:
    api_key = await ApiKeyService(session).authenticate(x_api_key)
    service = EvaluationService(session)
    results = []
    for flag_key in payload.flag_keys:
        results.append(
            await service.evaluate(
                api_key=api_key,
                payload=EvaluationRequest(
                    flag_key=flag_key,
                    environment_key=payload.environment_key,
                    user=payload.user,
                ),
            )
        )
    await session.commit()
    return BatchEvaluationResponse(results=results)
