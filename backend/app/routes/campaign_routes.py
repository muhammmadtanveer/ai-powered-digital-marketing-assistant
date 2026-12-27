
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db

from app.models.campaign import Campaign
from app.models.analytics import CampaignAnalytics
from app.models.recommendation import CampaignRecommendation

from app.schemas.campaign_schema import CampaignCreate, CampaignResponse


router = APIRouter()
logger = logging.getLogger(__name__)


# =========================================================
# CREATE CAMPAIGN
# =========================================================

@router.post("/create", response_model=CampaignResponse)
def create_campaign(
    campaign_data: CampaignCreate,
    db: Session = Depends(get_db)
):
    campaign = Campaign(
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
        status=campaign_data.status
    )

    try:
        db.add(campaign)
        db.commit()
        db.refresh(campaign)

        return campaign

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Failed to create campaign")

        raise HTTPException(
            status_code=500,
            detail="Failed to create campaign."
        )


# =========================================================
# GET USER CAMPAIGNS
# =========================================================

@router.get("/user/{user_id}", response_model=list[CampaignResponse])
def get_user_campaigns(
    user_id: int,
    db: Session = Depends(get_db)
):
    campaigns = (
        db.query(Campaign)
        .filter(Campaign.user_id == user_id)
        .order_by(Campaign.created_at.desc())
        .all()
    )

    return campaigns


# =========================================================
# GET SINGLE CAMPAIGN
# =========================================================

@router.get("/{campaign_id}", response_model=CampaignResponse)
def get_campaign(
    campaign_id: int,
    db: Session = Depends(get_db)
):
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id)
        .first()
    )

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return campaign


# =========================================================
# DELETE CAMPAIGN
# =========================================================

@router.delete("/{campaign_id}")
def delete_campaign(
    campaign_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    # Verify that the campaign belongs to this user.
    campaign = (
        db.query(Campaign)
        .filter(
            Campaign.id == campaign_id,
            Campaign.user_id == user_id
        )
        .first()
    )

    if campaign is None:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found for this user."
        )

    try:
        # Step 1: Delete related campaign analytics.
        db.query(CampaignAnalytics).filter(
            CampaignAnalytics.campaign_id == campaign_id
        ).delete(synchronize_session=False)

        # Step 2: Delete related campaign recommendations.
        db.query(CampaignRecommendation).filter(
            CampaignRecommendation.campaign_id == campaign_id
        ).delete(synchronize_session=False)

        # Step 3: Delete the campaign itself.
        db.delete(campaign)

        # Step 4: Commit all deletions together.
        db.commit()

        return {
            "status": "success",
            "message": "Campaign deleted successfully.",
            "campaign_id": campaign_id
        }

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error deleting campaign_id=%s for user_id=%s",
            campaign_id,
            user_id
        )

        raise HTTPException(
            status_code=500,
            detail="Campaign deletion failed due to a database error."
        )

    except Exception:
        db.rollback()

        logger.exception(
            "Unexpected error deleting campaign_id=%s for user_id=%s",
            campaign_id,
            user_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unexpected error while deleting campaign."
        )
