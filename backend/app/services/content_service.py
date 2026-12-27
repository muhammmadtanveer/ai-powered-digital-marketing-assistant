from sqlalchemy.orm import Session

from app.models.content import GeneratedContent
from app.ai.content_generator import generate_content
from app.schemas.content_schema import ContentGenerateRequest


def create_generated_content(
    db: Session,
    request: ContentGenerateRequest
):
    generated = generate_content(
        platform=request.platform,
        content_type=request.content_type,
        topic=request.topic
    )

    content = GeneratedContent(
        user_id=request.user_id,
        platform=request.platform,
        content_type=request.content_type,
        topic=request.topic,
        caption=generated["caption"],
        ad_copy=generated["ad_copy"],
        hashtags=generated["hashtags"],
        seo_title=generated["seo_title"],
        meta_description=generated["meta_description"],
        call_to_action=generated["call_to_action"]
    )

    db.add(content)
    db.commit()
    db.refresh(content)

    return content