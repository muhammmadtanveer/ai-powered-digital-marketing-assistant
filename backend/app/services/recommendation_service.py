import json
import re

from sqlalchemy.orm import Session
from langchain_ollama import ChatOllama

from app.models.campaign import Campaign
from app.models.analytics import CampaignAnalytics
from app.models.recommendation import CampaignRecommendation

from app.ml.prediction_model import predict_campaign


llm = ChatOllama(
    model="llama3.1",
    temperature=0.3
)


def extract_json(text):

    text = text.strip()

    text = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"```\s*$",
        "",
        text
    )

    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL
    )

    if not match:
        raise ValueError(
            "AI did not return valid JSON."
        )

    return json.loads(
        match.group(0)
    )


def generate_recommendations(
    db: Session,
    campaign_id: int
):

    # =========================
    # GET CAMPAIGN
    # =========================

    campaign = (
        db.query(Campaign)
        .filter(
            Campaign.id == campaign_id
        )
        .first()
    )

    if not campaign:
        return None


    # =========================
    # GET ANALYTICS
    # =========================

    analytics = (
        db.query(CampaignAnalytics)
        .filter(
            CampaignAnalytics.campaign_id ==
            campaign_id
        )
        .order_by(
            CampaignAnalytics.created_at.desc()
        )
        .first()
    )


    # =========================
    # CAMPAIGN DURATION
    # =========================

    duration = (
        campaign.end_date -
        campaign.start_date
    ).days

    if duration <= 0:
        duration = 1


    # =========================
    # ML PREDICTION
    # =========================

    prediction = predict_campaign(
        budget=float(campaign.budget),
        duration=duration,
        platform=campaign.platform,
        goal=campaign.goal
    )


    # =========================
    # ANALYTICS TEXT
    # =========================

    if analytics:

        analytics_text = f"""
Impressions: {analytics.impressions}
Clicks: {analytics.clicks}
Engagements: {analytics.engagements}
Conversions: {analytics.conversions}
CTR: {analytics.ctr:.2f}%
Engagement Rate: {analytics.engagement_rate:.2f}%
Conversion Rate: {analytics.conversion_rate:.2f}%
"""

    else:

        analytics_text = """
No campaign analytics are available yet.
"""


    # =========================
    # AI PROMPT
    # =========================

    prompt = f"""
You are an expert digital marketing strategist.

Analyze the campaign information, campaign analytics,
and machine learning prediction below.

Provide specific and practical marketing recommendations.

CAMPAIGN INFORMATION

Campaign Name:
{campaign.campaign_name}

Product/Service:
{campaign.product_service}

Platform:
{campaign.platform}

Campaign Goal:
{campaign.goal}

Target Audience:
{campaign.target_audience}

Budget:
PKR {campaign.budget}

Duration:
{duration} days

Description:
{campaign.description}

CAMPAIGN ANALYTICS

{analytics_text}

MACHINE LEARNING PREDICTION

Success Probability:
{prediction["success_probability"]}%

Risk Level:
{prediction["risk_level"]}

TASK

Generate recommendations for:

1. Platform strategy
2. Target audience
3. Content strategy
4. Budget strategy
5. Campaign timing
6. Overall marketing strategy

IMPORTANT

Return ONLY valid JSON.

Do not use markdown.

Use exactly these keys:

{{
    "platform_recommendation": "...",
    "audience_recommendation": "...",
    "content_recommendation": "...",
    "budget_recommendation": "...",
    "timing_recommendation": "...",
    "overall_recommendation": "..."
}}

Make the recommendations specific to this campaign.
Do not simply repeat the campaign information.
"""


    # =========================
    # CALL OLLAMA
    # =========================

    response = llm.invoke(
        prompt
    )

    ai_text = response.content


    print("\n==============================")
    print("OLLAMA RECOMMENDATION RESPONSE")
    print("==============================")
    print(ai_text)
    print("==============================\n")


    # =========================
    # PARSE AI RESPONSE
    # =========================

    try:

        recommendations = extract_json(
            ai_text
        )

    except Exception as error:

        print(
            "AI JSON parsing error:",
            error
        )

        recommendations = {

            "platform_recommendation":
                "Review platform performance and focus on channels generating stronger engagement and conversions.",

            "audience_recommendation":
                "Refine the target audience using campaign performance data and audience-specific messaging.",

            "content_recommendation":
                "Create engaging content with a clear value proposition and strong call-to-action.",

            "budget_recommendation":
                "Monitor conversion performance before making significant budget changes.",

            "timing_recommendation":
                "Analyze performance by time period and increase activity during stronger-performing periods.",

            "overall_recommendation":
                "Continuously optimize the campaign using analytics, prediction results, audience behavior, and conversion performance."
        }


    # =========================
    # SAVE / UPDATE DATABASE
    # =========================

    saved_recommendations = (
        db.query(CampaignRecommendation)
        .filter(
            CampaignRecommendation.campaign_id ==
            campaign_id
        )
        .first()
    )


    if saved_recommendations:

        saved_recommendations.platform_recommendation = (
            recommendations.get(
                "platform_recommendation",
                ""
            )
        )

        saved_recommendations.audience_recommendation = (
            recommendations.get(
                "audience_recommendation",
                ""
            )
        )

        saved_recommendations.content_recommendation = (
            recommendations.get(
                "content_recommendation",
                ""
            )
        )

        saved_recommendations.budget_recommendation = (
            recommendations.get(
                "budget_recommendation",
                ""
            )
        )

        saved_recommendations.timing_recommendation = (
            recommendations.get(
                "timing_recommendation",
                ""
            )
        )

        saved_recommendations.overall_recommendation = (
            recommendations.get(
                "overall_recommendation",
                ""
            )
        )

    else:

        saved_recommendations = CampaignRecommendation(

            campaign_id=campaign_id,

            platform_recommendation=
                recommendations.get(
                    "platform_recommendation",
                    ""
                ),

            audience_recommendation=
                recommendations.get(
                    "audience_recommendation",
                    ""
                ),

            content_recommendation=
                recommendations.get(
                    "content_recommendation",
                    ""
                ),

            budget_recommendation=
                recommendations.get(
                    "budget_recommendation",
                    ""
                ),

            timing_recommendation=
                recommendations.get(
                    "timing_recommendation",
                    ""
                ),

            overall_recommendation=
                recommendations.get(
                    "overall_recommendation",
                    ""
                )
        )

        db.add(
            saved_recommendations
        )


    db.commit()

    db.refresh(
        saved_recommendations
    )


    # =========================
    # RETURN RESULT
    # =========================

    return {

        "campaign_id":
            campaign_id,

        "platform_recommendation":
            saved_recommendations.platform_recommendation,

        "audience_recommendation":
            saved_recommendations.audience_recommendation,

        "content_recommendation":
            saved_recommendations.content_recommendation,

        "budget_recommendation":
            saved_recommendations.budget_recommendation,

        "timing_recommendation":
            saved_recommendations.timing_recommendation,

        "overall_recommendation":
            saved_recommendations.overall_recommendation
    }