from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics_schema import (
    AnalyticsCreate,
    AnalyticsResponse
)
from app.services.analytics_service import (
    create_analytics,
    get_campaign_analytics
)


router = APIRouter()


@router.post(
    "/create",
    response_model=AnalyticsResponse
)
def create_campaign_analytics(
    data: AnalyticsCreate,
    db: Session = Depends(get_db)
):
    return create_analytics(db, data)


@router.get(
    "/campaign/{campaign_id}",
    response_model=AnalyticsResponse
)
def get_analytics(
    campaign_id: int,
    db: Session = Depends(get_db)
):
    analytics = get_campaign_analytics(
        db,
        campaign_id
    )

    if not analytics:
        raise HTTPException(
            status_code=404,
            detail="Analytics not found"
        )

    return analytics