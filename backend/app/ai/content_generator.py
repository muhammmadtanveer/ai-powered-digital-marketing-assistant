
import json
import re

from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3.1",
    temperature=0.4,
)

REQUIRED_STRING_FIELDS = [
    "caption",
    "ad_copy",
    "hashtags",
    "seo_title",
    "meta_description",
    "call_to_action",
    "facebook_headline",
    "facebook_post",
    "facebook_description",
    "facebook_cta",
    "poster_headline",
    "poster_subheadline",
    "poster_body",
    "poster_cta",
    "poster_visual_direction",
    "poster_color_direction",
    "poster_layout",
]


def extract_json(text: str) -> dict:
    """Extract and parse a JSON object from the AI response."""
    text = text.strip()

    text = re.sub(
        r"^```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\s*```$", "", text)

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI did not return a JSON object.")

    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError as error:
        raise ValueError(
            f"AI returned invalid JSON: {error}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("AI response must be a JSON object.")

    return data


def validate_content(data: dict) -> dict:
    """Validate required marketing fields and their data types."""
    missing = [
        field
        for field in REQUIRED_STRING_FIELDS
        if field not in data
        or not isinstance(data[field], str)
        or not data[field].strip()
    ]

    if missing:
        raise ValueError(
            "AI response has missing or invalid fields: "
            + ", ".join(missing)
        )

    benefits = data.get("facebook_benefits")

    if (
        not isinstance(benefits, list)
        or len(benefits) != 4
        or any(
            not isinstance(item, str) or not item.strip()
            for item in benefits
        )
    ):
        raise ValueError(
            "facebook_benefits must contain exactly "
            "four non-empty strings."
        )

    return {
        field: data[field].strip()
        for field in REQUIRED_STRING_FIELDS
    } | {
        "facebook_benefits": [
            item.strip() for item in benefits
        ]
    }


def generate_marketing_content(
    platform: str,
    content_type: str,
    topic: str,
) -> dict:
    """Generate and validate a complete marketing package."""

    prompt = f"""
You are an expert digital marketing strategist,
social media copywriter, and advertising creative director.

Generate a complete, professional marketing package using
the campaign information below.

Platform: {platform}
Content type: {content_type}
Campaign brief:
{topic}

Return ONLY valid JSON with exactly these fields:

{{
  "caption": "Engaging social media caption",
  "ad_copy": "Persuasive advertising copy",
  "hashtags": "#tag1 #tag2 #tag3 #tag4 #tag5 #tag6",
  "seo_title": "Concise SEO title",
  "meta_description": "SEO-friendly description",
  "call_to_action": "Clear call to action",
  "facebook_headline": "Short attention-grabbing headline",
  "facebook_post": "Complete Facebook post with paragraphs and relevant hashtags",
  "facebook_description": "Short supporting description",
  "facebook_benefits": [
    "Benefit one",
    "Benefit two",
    "Benefit three",
    "Benefit four"
  ],
  "facebook_cta": "Facebook-specific call to action",
  "poster_headline": "Headline of approximately eight words or fewer",
  "poster_subheadline": "Concise supporting statement",
  "poster_body": "Short poster information",
  "poster_cta": "Short poster button text",
  "poster_visual_direction": "Subject, imagery and visual hierarchy",
  "poster_color_direction": "Professional campaign-appropriate colors",
  "poster_layout": "Logo, headline, visual, details, CTA and footer placement"
}}

Requirements:
- Tailor all content to the supplied campaign and audience.
- Write natural, professional, persuasive content.
- Generate 6–10 relevant hashtags.
- Include exactly four concise Facebook benefits.
- Keep poster text short enough for visual placement.
- Avoid unsupported claims, invented discounts, and fabricated facts.
- Return all 18 fields with non-empty string values, except
  facebook_benefits, which must be an array of exactly four
  non-empty strings.
- Return JSON only, with no Markdown fences or explanations.
"""

    try:
        response = llm.invoke(prompt)
        raw_content = response.content

        if not isinstance(raw_content, str):
            raise ValueError("AI returned an unexpected response type.")

        data = extract_json(raw_content)
        return validate_content(data)

    except Exception as error:
        print("AI CONTENT GENERATION ERROR:", error)
        raise
