from pydantic import BaseModel
from typing import List


class ContentGenerationRequest(BaseModel):
    user_id: int
    platform: str
    content_type: str
    topic: str


class ContentGenerationResponse(BaseModel):
    id: int | None = None

    user_id: int
    platform: str
    content_type: str
    topic: str

    # General marketing content
    caption: str
    ad_copy: str
    hashtags: str
    seo_title: str
    meta_description: str
    call_to_action: str

    # Facebook post
    facebook_headline: str
    facebook_post: str
    facebook_description: str
    facebook_benefits: List[str]
    facebook_cta: str

    # Poster
    poster_headline: str
    poster_subheadline: str
    poster_body: str
    poster_cta: str
    poster_visual_direction: str
    poster_color_direction: str
    poster_layout: str