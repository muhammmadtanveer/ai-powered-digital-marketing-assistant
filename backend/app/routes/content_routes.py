from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.content import GeneratedContent

from app.schemas.content_schema import (
    ContentGenerationRequest,
    ContentGenerationResponse
)

from app.ai.content_generator import (
    generate_marketing_content
)


router = APIRouter()


@router.post(
    "/generate",
    response_model=ContentGenerationResponse
)
def generate_content(
    data: ContentGenerationRequest,
    db: Session = Depends(get_db)
):

    try:

        # -----------------------------
        # Generate AI marketing package
        # -----------------------------

        generated = generate_marketing_content(
            platform=data.platform,
            content_type=data.content_type,
            topic=data.topic
        )


        # -----------------------------
        # Save general content
        # -----------------------------

        content = GeneratedContent(

            user_id=data.user_id,

            platform=data.platform,

            content_type=data.content_type,

            topic=data.topic,

            caption=
                generated["caption"],

            ad_copy=
                generated["ad_copy"],

            hashtags=
                generated["hashtags"],

            seo_title=
                generated["seo_title"],

            meta_description=
                generated["meta_description"],

            call_to_action=
                generated["call_to_action"]

        )


        db.add(content)

        db.commit()

        db.refresh(content)


        # -----------------------------
        # Return complete package
        # -----------------------------

        return {

            "id":
                content.id,

            "user_id":
                content.user_id,

            "platform":
                content.platform,

            "content_type":
                content.content_type,

            "topic":
                content.topic,

            "caption":
                generated["caption"],

            "ad_copy":
                generated["ad_copy"],

            "hashtags":
                generated["hashtags"],

            "seo_title":
                generated["seo_title"],

            "meta_description":
                generated["meta_description"],

            "call_to_action":
                generated["call_to_action"],


            # Facebook

            "facebook_headline":
                generated[
                    "facebook_headline"
                ],

            "facebook_post":
                generated[
                    "facebook_post"
                ],

            "facebook_description":
                generated[
                    "facebook_description"
                ],

            "facebook_benefits":
                generated[
                    "facebook_benefits"
                ],

            "facebook_cta":
                generated[
                    "facebook_cta"
                ],


            # Poster

            "poster_headline":
                generated[
                    "poster_headline"
                ],

            "poster_subheadline":
                generated[
                    "poster_subheadline"
                ],

            "poster_body":
                generated[
                    "poster_body"
                ],

            "poster_cta":
                generated[
                    "poster_cta"
                ],

            "poster_visual_direction":
                generated[
                    "poster_visual_direction"
                ],

            "poster_color_direction":
                generated[
                    "poster_color_direction"
                ],

            "poster_layout":
                generated[
                    "poster_layout"
                ]

        }


    except Exception as error:

        db.rollback()

        print(
            "CONTENT ROUTE ERROR:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=
                f"Content generation failed: {str(error)}"
        )