from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    DateTime
)

from sqlalchemy.sql import func

from app.database import Base


class GeneratedContent(Base):

    __tablename__ = "generated_contents"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    platform = Column(
        String(50),
        nullable=False
    )

    content_type = Column(
        String(100),
        nullable=False
    )

    topic = Column(
        Text,
        nullable=False
    )

    caption = Column(
        Text,
        nullable=True
    )

    ad_copy = Column(
        Text,
        nullable=True
    )

    hashtags = Column(
        Text,
        nullable=True
    )

    seo_title = Column(
        String(255),
        nullable=True
    )

    meta_description = Column(
        Text,
        nullable=True
    )

    call_to_action = Column(
        String(255),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )