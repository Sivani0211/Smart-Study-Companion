
import logging

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from models.user import User

from study.schemas.quiz import QuizRequest
from study.services.quiz_service import generate_mcq_quiz


router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/generate-quiz")
def generate_quiz(
    request: QuizRequest,
    current_user: User = Depends(get_current_user)
):
    if not request.pdf_text or not request.pdf_text.strip():
        raise HTTPException(
            status_code=400,
            detail="PDF text cannot be empty."
        )

    try:
        quiz = generate_mcq_quiz(
            request.pdf_text,
            request.number_of_questions
        )

        return {
            "status": "success",
            "message": "MCQ quiz generated successfully.",
            "student_id": current_user.id,
            "total_questions": len(quiz["questions"]),
            "quiz": quiz
        }

    except ValueError as e:
        logger.exception("Quiz generation or validation failed.")

        raise HTTPException(
            status_code=502,
            detail=str(e)
        )

    except Exception as e:
        logger.exception("Unexpected error while generating quiz.")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating the quiz."
        )
