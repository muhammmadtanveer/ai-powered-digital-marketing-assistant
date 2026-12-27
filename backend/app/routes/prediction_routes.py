from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.campaign import Campaign
from app.schemas.prediction_schema import (
    PredictionRequest,
    PredictionResponse
)
from app.ml.prediction_model import predict_campaign


router = APIRouter()


@router.post(
    "/predict",
    response_model=PredictionResponse
)
def predict_campaign_success(
    data: PredictionRequest,
    db: Session = Depends(get_db)
):

    campaign = (
        db.query(Campaign)
        .filter(
            Campaign.id == data.campaign_id
        )
        .first()
    )

    if not campaign:

        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    duration = (
        campaign.end_date -
        campaign.start_date
    ).days

    if duration <= 0:
        duration = 1


    prediction = predict_campaign(
        budget=float(campaign.budget),
        duration=duration,
        platform=campaign.platform,
        goal=campaign.goal
    )


    probability = prediction[
        "success_probability"
    ]


    if probability >= 70:

        expected_performance = "High"

        recommendation = (
            "The campaign has a strong predicted "
            "success probability. Continue monitoring "
            "performance after launch and optimize "
            "based on real campaign analytics."
        )


    elif probability >= 40:

        expected_performance = "Moderate"

        recommendation = (
            "The campaign has moderate predicted "
            "success probability. Consider optimizing "
            "the target audience, content strategy, "
            "platform selection, or budget allocation."
        )


    else:

        expected_performance = "Low"

        recommendation = (
            "The campaign has a lower predicted "
            "success probability. Consider reviewing "
            "the campaign strategy, audience targeting, "
            "content, platform and budget before launch."
        )


    return {

        "campaign_id":
            campaign.id,

        "campaign_name":
            campaign.campaign_name,

        "product_service":
            campaign.product_service,

        "platform":
            campaign.platform,

        "goal":
            campaign.goal,

        "target_audience":
            campaign.target_audience,

        "budget":
            float(campaign.budget),

        "duration":
            duration,

        "success_probability":
            probability,

        "expected_performance":
            expected_performance,

        "risk_level":
            prediction["risk_level"],

        "recommendation":
            recommendation
    }