from pydantic import BaseModel


class PredictionRequest(BaseModel):
    campaign_id: int


class PredictionResponse(BaseModel):
    campaign_id: int

    campaign_name: str
    product_service: str
    platform: str
    goal: str
    target_audience: str
    budget: float
    duration: int

    success_probability: float
    expected_performance: str
    risk_level: str
    recommendation: str