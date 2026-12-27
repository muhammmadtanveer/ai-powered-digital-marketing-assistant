from pydantic import BaseModel


class RecommendationRequest(BaseModel):
    campaign_id: int


class RecommendationResponse(BaseModel):
    campaign_id: int
    platform_recommendation: str
    audience_recommendation: str
    content_recommendation: str
    budget_recommendation: str
    timing_recommendation: str
    overall_recommendation: str