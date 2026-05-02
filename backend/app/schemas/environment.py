from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import EnvironmentName


class EnvironmentCreate(BaseModel):
    name: EnvironmentName
    key: str = Field(min_length=2, max_length=80, pattern=r"^[a-z0-9_-]+$")
    description: str | None = Field(default=None, max_length=500)
    is_production: bool = False


class EnvironmentRead(BaseModel):
    id: str
    project_id: str
    name: EnvironmentName
    key: str
    description: str | None
    is_production: bool
    created_at: datetime

    model_config = {"from_attributes": True}
