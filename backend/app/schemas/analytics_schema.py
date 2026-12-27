from pydantic import BaseModel


class AnalyticsCreate(BaseModel):
    campaign_id: int
    impressions: int = 0
    clicks: int = 0
    engagements: int = 0
    conversions: int = 0


class AnalyticsResponse(BaseModel):
    id: int
    campaign_id: int
    impressions: int
    clicks: int
    engagements: int
    conversions: int
    ctr: float
    engagement_rate: float
    conversion_rate: float

    class Config:
        from_attributes = True