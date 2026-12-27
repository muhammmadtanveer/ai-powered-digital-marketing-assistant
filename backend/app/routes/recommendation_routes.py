from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.recommendation_schema import (
    RecommendationRequest,
    RecommendationResponse
)

from app.services.recommendation_service import (
    generate_recommendations
)


router = APIRouter()


@router.post(
    "/generate",
    response_model=RecommendationResponse
)
def generate_campaign_recommendations(
    data: RecommendationRequest,
    db: Session = Depends(get_db)
):

    recommendations = generate_recommendations(
        db,
        data.campaign_id
    )

    if not recommendations:

        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return recommendations