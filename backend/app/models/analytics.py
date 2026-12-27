from sqlalchemy import Column, Integer, Float, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


class CampaignAnalytics(Base):
    __tablename__ = "campaign_analytics"

    id = Column(Integer, primary_key=True, index=True)

    campaign_id = Column(
        Integer,
        ForeignKey("campaigns.id"),
        nullable=False
    )

    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    engagements = Column(Integer, default=0)
    conversions = Column(Integer, default=0)

    ctr = Column(Float, default=0.0)
    engagement_rate = Column(Float, default=0.0)
    conversion_rate = Column(Float, default=0.0)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )