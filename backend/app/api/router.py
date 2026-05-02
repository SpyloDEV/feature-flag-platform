from fastapi import APIRouter

from app.api.routes import (
    analytics,
    api_keys,
    audit_logs,
    auth,
    environments,
    evaluation,
    flags,
    organizations,
    projects,
    rules,
    segments,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(organizations.router)
api_router.include_router(projects.router)
api_router.include_router(environments.router)
api_router.include_router(flags.router)
api_router.include_router(rules.router)
api_router.include_router(segments.router)
api_router.include_router(evaluation.router)
api_router.include_router(api_keys.router)
api_router.include_router(analytics.router)
api_router.include_router(audit_logs.router)
