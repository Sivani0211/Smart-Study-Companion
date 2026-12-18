
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models.user import User

from study.services.analytics_service import get_study_analytics
from study.schemas.analytics import StudyAnalyticsResponse


router = APIRouter()


@router.get(
    "/analytics",
    response_model=StudyAnalyticsResponse
)
def study_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        analytics = get_study_analytics(
            db=db,
            student_id=current_user.id
        )

        return analytics

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not generate study analytics: {str(e)}"
        )
