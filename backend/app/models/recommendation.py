from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


class CampaignRecommendation(Base):

    __tablename__ = "campaign_recommendations"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    campaign_id = Column(
        Integer,
        ForeignKey("campaigns.id"),
        nullable=False,
        unique=True
    )

    platform_recommendation = Column(
        Text,
        nullable=True
    )

    audience_recommendation = Column(
        Text,
        nullable=True
    )

    content_recommendation = Column(
        Text,
        nullable=True
    )

    budget_recommendation = Column(
        Text,
        nullable=True
    )

    timing_recommendation = Column(
        Text,
        nullable=True
    )

    overall_recommendation = Column(
        Text,
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )