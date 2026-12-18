
from datetime import date

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from models.user import User

from study.schemas.timetable import StudyTimetableRequest
from study.services.timetable_service import generate_study_timetable
from study.services.rag_service import retrieve_document_content


router = APIRouter()


@router.post("/generate-timetable")
def generate_timetable(
    request: StudyTimetableRequest,
    current_user: User = Depends(get_current_user)
):
    if request.exam_date <= date.today():
        raise HTTPException(
            status_code=400,
            detail="Exam date must be in the future."
        )

    try:
        subjects = request.subjects

        # Reuse the previously uploaded and indexed PDF.
        if request.document_id:
            pdf_content = retrieve_document_content(
                student_id=current_user.id,
                document_id=request.document_id
            )

            if not pdf_content.strip():
                raise HTTPException(
                    status_code=404,
                    detail=(
                        "The uploaded PDF could not be found. "
                        "Please upload the document again."
                    )
                )

            # Use the uploaded PDF content as the study material.
            subjects = [
                {
                    "subject_name": "Uploaded PDF Study Material",
                    "difficulty": "medium",
                    "topics": [pdf_content]
                }
            ]

        timetable = generate_study_timetable(
            subjects=subjects,
            exam_date=request.exam_date,
            daily_available_hours=request.daily_available_hours
        )

        return {
            "status": "success",
            "message": "Personalized study timetable generated successfully",
            "student_id": current_user.id,
            "document_id": request.document_id,
            "timetable": timetable
        }

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Timetable generation failed: {str(e)}"
        )
