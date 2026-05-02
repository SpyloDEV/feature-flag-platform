from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import install_exception_handlers
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        summary="Feature flag and experimentation platform API for safe rollouts, targeting, evaluation, analytics, and auditability.",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        openapi_tags=[
            {"name": "Authentication", "description": "JWT login and identity."},
            {"name": "Organizations", "description": "Organizations and ownership."},
            {"name": "Projects", "description": "Product projects and team access."},
            {
                "name": "Environments",
                "description": "Development, staging, and production scopes.",
            },
            {
                "name": "Feature Flags",
                "description": "Flag lifecycle, types, defaults, and archive flow.",
            },
            {
                "name": "Rules",
                "description": "Targeting, rollout, and kill-switch rules.",
            },
            {"name": "Segments", "description": "Reusable user targeting groups."},
            {
                "name": "Evaluation",
                "description": "API-key protected flag evaluation endpoints.",
            },
            {"name": "API Keys", "description": "Scoped SDK credentials."},
            {
                "name": "Analytics",
                "description": "Flag usage, rollout health, and latency metrics.",
            },
            {"name": "Audit Logs", "description": "Platform activity trail."},
            {"name": "Health", "description": "Service readiness checks."},
        ],
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.backend_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    install_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/health", tags=["Health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "environment": settings.environment}

    return app


app = create_app()
