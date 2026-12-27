from sqlalchemy.orm import Session

from app.models.analytics import CampaignAnalytics
from app.schemas.analytics_schema import AnalyticsCreate


def create_analytics(
    db: Session,
    data: AnalyticsCreate
):
    ctr = 0.0
    engagement_rate = 0.0
    conversion_rate = 0.0

    if data.impressions > 0:
        ctr = (data.clicks / data.impressions) * 100
        engagement_rate = (
            data.engagements / data.impressions
        ) * 100
        conversion_rate = (
            data.conversions / data.impressions
        ) * 100

    analytics = CampaignAnalytics(
        campaign_id=data.campaign_id,
        impressions=data.impressions,
        clicks=data.clicks,
        engagements=data.engagements,
        conversions=data.conversions,
        ctr=ctr,
        engagement_rate=engagement_rate,
        conversion_rate=conversion_rate
    )

    db.add(analytics)
    db.commit()
    db.refresh(analytics)

    return analytics


def get_campaign_analytics(
    db: Session,
    campaign_id: int
):
    return (
        db.query(CampaignAnalytics)
        .filter(
            CampaignAnalytics.campaign_id == campaign_id
        )
        .order_by(
            CampaignAnalytics.created_at.desc()
        )
        .first()
    )