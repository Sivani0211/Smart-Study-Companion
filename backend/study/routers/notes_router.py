
import logging

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from models.user import User
from study.schemas.notes import StudyNotesRequest
from study.services.gemini_service import generate_study_notes


router = APIRouter()

logger = logging.getLogger(__name__)


@router.post("/generate-notes")
def generate_notes(
    request: StudyNotesRequest,
    current_user: User = Depends(get_current_user)
):
    if not request.pdf_text or not request.pdf_text.strip():
        raise HTTPException(
            status_code=400,
            detail="PDF text cannot be empty."
        )

    try:
        notes = generate_study_notes(request.pdf_text)

        return {
            "status": "success",
            "message": "Study notes generated successfully.",
            "student_id": current_user.id,
            "study_notes": notes
        }

    except HTTPException:
        raise

    except Exception as error:
        logger.exception(
            "Study notes generation failed."
        )

        raise HTTPException(
            status_code=502,
            detail=f"Study notes generation failed: {str(error)}"
        ) from error
