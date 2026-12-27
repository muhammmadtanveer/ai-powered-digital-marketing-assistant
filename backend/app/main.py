
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine

# Models: register all tables before create_all()
from app.models.user import User
from app.models.campaign import Campaign
from app.models.content import GeneratedContent
from app.models.analytics import CampaignAnalytics
from app.models.recommendation import CampaignRecommendation
from app.models.meta_connection import MetaConnection

# Routes
from app.routes import (
    auth_routes,
    campaign_routes,
    content_routes,
    analytics_routes,
    recommendation_routes,
    prediction_routes,
    report_routes,
)
from app.routes.meta import router as meta_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI-Powered Digital Marketing Assistant API",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    auth_routes.router,
    prefix="/auth",
    tags=["Authentication"],
)

app.include_router(
    campaign_routes.router,
    prefix="/campaigns",
    tags=["Campaigns"],
)

app.include_router(
    content_routes.router,
    prefix="/content",
    tags=["AI Content Generation"],
)

app.include_router(
    analytics_routes.router,
    prefix="/analytics",
    tags=["Campaign Analytics"],
)

app.include_router(
    prediction_routes.router,
    prefix="/prediction",
    tags=["Campaign Prediction"],
)

app.include_router(
    recommendation_routes.router,
    prefix="/recommendations",
    tags=["AI Marketing Recommendations"],
)

app.include_router(
    report_routes.router,
    prefix="/reports",
    tags=["Campaign Reports"],
)

app.include_router(meta_router)


@app.get("/")
def home():
    return {
        "message": "AI-Powered Digital Marketing Assistant Backend Running"
    }
