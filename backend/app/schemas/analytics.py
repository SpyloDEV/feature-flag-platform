from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    total_flags: int
    active_flags: int
    total_segments: int
    total_evaluations: int
    enabled_evaluations: int
    disabled_evaluations: int
    average_latency_ms: float
    evaluations_per_day: list[dict]
    top_flags: list[dict]
