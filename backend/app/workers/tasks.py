from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.refresh_rollout_analytics")
def refresh_rollout_analytics(project_id: str) -> dict[str, str]:
    return {"project_id": project_id, "status": "analytics_refreshed"}
