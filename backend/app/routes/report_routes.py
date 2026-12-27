from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.report_schema import (
    ReportRequest,
    ReportResponse
)

from app.services.report_service import (
    generate_report
)


router = APIRouter()


@router.post(
    "/generate",
    response_model=ReportResponse
)
def create_campaign_report(
    data: ReportRequest,
    db: Session = Depends(get_db)
):

    report = generate_report(
        db,
        data.campaign_id
    )

    if not report:

        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return report