from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class InvestigationRequest(BaseModel):
    request: str = Field(
        min_length=10,
        max_length=5000,
        description="Enterprise investigation request"
    )


class InvestigationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    request: str
    task_type: str
    plan: list[str]
    analysis: dict[str, Any]
    validation: dict[str, Any]
    report: str
    created_at: datetime


class InvestigationListResponse(BaseModel):
    items: list[InvestigationResponse]
    total: int
    limit: int
    offset: int
