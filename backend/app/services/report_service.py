
from sqlalchemy.orm import Session

from app.models.campaign import Campaign
from app.models.content import GeneratedContent


def generate_report(
    db: Session,
    campaign_id: int,
) -> dict | None:

    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == campaign_id)
        .first()
    )

    if not campaign:
        return None

    contents = (
        db.query(GeneratedContent)
        .filter(
            GeneratedContent.user_id == campaign.user_id
        )
        .order_by(GeneratedContent.created_at.desc())
        .all()
    )

    campaign_data = {
        "id": campaign.id,
        "campaign_name": campaign.campaign_name,
        "product_service": campaign.product_service,
        "platform": campaign.platform,
        "goal": campaign.goal,
        "target_audience": campaign.target_audience,
        "budget": float(campaign.budget or 0),
        "start_date": (
            campaign.start_date.isoformat()
            if campaign.start_date else None
        ),
        "end_date": (
            campaign.end_date.isoformat()
            if campaign.end_date else None
        ),
        "description": campaign.description,
        "status": campaign.status,
    }

    content_data = [
        {
            "id": item.id,
            "platform": item.platform,
            "content_type": item.content_type,
            "topic": item.topic,
            "caption": item.caption,
            "ad_copy": item.ad_copy,
            "hashtags": item.hashtags,
            "seo_title": item.seo_title,
            "meta_description": item.meta_description,
            "call_to_action": item.call_to_action,
            "created_at": (
                item.created_at.isoformat()
                if item.created_at else None
            ),
        }
        for item in contents
    ]

    return {
        "campaign": campaign_data,
        "analytics": None,
        "prediction": None,
        "recommendations": None,
        "generated_content": content_data,
    }
