
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models.user import User

from agents.study_agent.schemas import (
    StudyAgentRequest,
    StudyAgentResponse
)

from agents.study_agent.workflow import run_study_agent


router = APIRouter()


@router.post(
    "/agent",
    response_model=StudyAgentResponse
)
def run_agent(
    request: StudyAgentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    query = request.user_query.lower()

    # STEP 1: PREPARE TOOL INPUT
    tool_input = {}

    if request.pdf_text:
        tool_input["pdf_text"] = request.pdf_text

    if request.document_id:
        tool_input["document_id"] = request.document_id

    if request.number_of_questions:
        tool_input["number_of_questions"] = request.number_of_questions

    # STEP 2: VALIDATE NOTES AND QUIZ
    if any(word in query for word in ["notes", "note", "quiz", "mcq"]):

        if not request.pdf_text:
            raise HTTPException(
                status_code=400,
                detail="PDF text is required. Upload your PDF first."
            )

    # STEP 3: PREPARE TIMETABLE INPUT
    if any(word in query for word in ["timetable", "schedule"]):

        if not request.subjects:
            raise HTTPException(
                status_code=400,
                detail="Please provide your subjects and topics."
            )

        if not request.exam_date:
            raise HTTPException(
                status_code=400,
                detail="Please provide your examination date."
            )

        if request.daily_available_hours is None:
            raise HTTPException(
                status_code=400,
                detail="Please provide your daily available study hours."
            )

        tool_input["subjects"] = [
            subject.model_dump()
            for subject in request.subjects
        ]

        tool_input["exam_date"] = request.exam_date.isoformat()

        tool_input["daily_available_hours"] = (
            request.daily_available_hours
        )

    # STEP 4: PREPARE STUDY PROGRESS INPUT
    if any(word in query for word in ["record", "log", "track"]):

        if not request.subject_name:
            raise HTTPException(
                status_code=400,
                detail="Subject name is required."
            )

        if not request.topic_name:
            raise HTTPException(
                status_code=400,
                detail="Topic name is required."
            )

        if request.study_duration is None:
            raise HTTPException(
                status_code=400,
                detail="Study duration is required."
            )

        tool_input["subject_name"] = request.subject_name
        tool_input["topic_name"] = request.topic_name
        tool_input["study_duration"] = request.study_duration
        tool_input["completion_status"] = request.completion_status

    # STEP 5: EXECUTE STUDY AGENT
    try:

        result = run_study_agent(
            student_id=current_user.id,
            user_query=request.user_query,
            tool_input=tool_input,
            db=db
        )

        # STEP 6: RETURN COMPLETE AGENT RESPONSE
        return StudyAgentResponse(
            status="success",
            student_id=current_user.id,
            user_query=request.user_query,
            detected_intent=result["intent"],
            response=result["final_response"],
            evaluation=result["evaluation"],
            retry_count=result["retry_count"]
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Study Agent failed: {str(e)}"
        )
