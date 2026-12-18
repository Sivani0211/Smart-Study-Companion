
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from auth import get_current_user
from models.user import User

from study.schemas.progress import StudyProgressRequest
from study.services.progress_service import (
    create_study_progress,
    get_student_progress
)


router = APIRouter()


# Record a study session
@router.post("/record-progress")
def record_progress(
    request: StudyProgressRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        progress = create_study_progress(
            db=db,
            student_id=current_user.id,
            progress_data=request
        )

        return {
            "status": "success",
            "message": "Study progress recorded successfully",
            "progress": {
                "id": progress.id,
                "student_id": progress.student_id,
                "subject_name": progress.subject_name,
                "topic_name": progress.topic_name,
                "study_duration": progress.study_duration,
                "completion_status": progress.completion_status,
                "study_date": progress.study_date
            }
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Could not record study progress: {str(e)}"
        )


# Get student study history
@router.get("/my-progress")
def my_progress(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        progress_records = get_student_progress(
            db=db,
            student_id=current_user.id
        )

        return {
            "status": "success",
            "student_id": current_user.id,
            "total_sessions": len(progress_records),
            "progress": progress_records
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve study progress: {str(e)}"
        )
