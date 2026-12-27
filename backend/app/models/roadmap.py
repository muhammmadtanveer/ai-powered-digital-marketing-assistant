from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)

from app.database import Base


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    module_id = Column(
        Integer,
        ForeignKey("roadmap_modules.id"),
        nullable=False,
        index=True
    )

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    level = Column(
        String(50),
        nullable=False,
        default="Beginner"
    )

    order_number = Column(
        Integer,
        nullable=False,
        default=1
    )

    status = Column(
        String(50),
        nullable=False,
        default="Not Started"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )