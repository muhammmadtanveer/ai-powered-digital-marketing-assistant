from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.campaign import Campaign
from app.models.user import User
from app.schemas.campaign_schema import CampaignCreate

def create_campaign(campaign_data: CampaignCreate, db: Session):
    user = db.query(User).filter(User.id == campaign_data.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_campaign = Campaign(
        user_id=campaign_data.user_id,
        campaign_name=campaign_data.campaign_name,
        product_service=campaign_data.product_service,
        platform=campaign_data.platform,
        goal=campaign_data.goal,
        target_audience=campaign_data.target_audience,
        budget=campaign_data.budget,
        start_date=campaign_data.start_date,
        end_date=campaign_data.end_date,
        description=campaign_data.description,
        status="Active"
    )

    db.add(new_campaign)
    db.commit()
    db.refresh(new_campaign)

    return {
        "message": "Campaign created successfully",
        "campaign": new_campaign
    }

def get_user_campaigns(user_id: int, db: Session):
    campaigns = (
        db.query(Campaign)
        .filter(Campaign.user_id == user_id)
        .order_by(Campaign.id.desc())
        .all()
    )

    return campaigns