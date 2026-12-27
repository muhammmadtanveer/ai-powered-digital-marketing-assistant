from pydantic import BaseModel
from datetime import date

class CampaignCreate(BaseModel):
    user_id: int
    campaign_name: str
    product_service: str
    platform: str
    goal: str
    target_audience: str
    budget: float
    start_date: date
    end_date: date
    description: str | None = None

class CampaignResponse(BaseModel):
    id: int
    user_id: int
    campaign_name: str
    product_service: str
    platform: str
    goal: str
    target_audience: str
    budget: float
    start_date: date
    end_date: date
    description: str | None = None
    status: str

    class Config:
        from_attributes = True