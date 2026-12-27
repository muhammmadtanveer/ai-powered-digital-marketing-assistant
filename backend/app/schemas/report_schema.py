
from typing import Any
from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    campaign_id: int
    user_id: int


class ReportResponse(BaseModel):
    campaign: dict[str, Any] = Field(default_factory=dict)
    analytics: dict[str, Any] | None = None
    prediction: dict[str, Any] | None = None
    recommendations: dict[str, Any] | None = None
    generated_content: list[dict[str, Any]] = Field(default_factory=list)


class CampaignReportResponse(ReportResponse):
    pass
