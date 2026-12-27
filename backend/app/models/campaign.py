from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    campaign_name = Column(String(150), nullable=False)
    product_service = Column(String(150), nullable=False)
    platform = Column(String(100), nullable=False)
    goal = Column(String(100), nullable=False)
    target_audience = Column(String(200), nullable=False)
    budget = Column(Float, nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    description = Column(String(500), nullable=True)
    status = Column(String(50), default="Active")

    created_at = Column(DateTime(timezone=True), server_default=func.now())