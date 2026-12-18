
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException

from auth import get_current_user
from models.user import User

from agents.career_agent.resume_processor import extract_resume_text
from agents.career_agent.workflow import run_career_agent
from agents.career_agent.schemas import CareerAgentResponse


router = APIRouter(
    prefix="/career",
    tags=["Career Agent"]
)


@router.post(
    "/agent",
    response_model=CareerAgentResponse
)
async def run_career_agent_api(
    resume: UploadFile = File(...),
    career_goal: str = Form(None),
    target_role: str = Form(None),
    current_user: User = Depends(get_current_user)
):

    try:
        # Validate uploaded file
        if resume.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Only PDF resumes are allowed."
            )

        resume_bytes = await resume.read()

        if len(resume_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="Resume file must not exceed 10 MB."
            )

        # Extract text from uploaded resume
        resume_text = extract_resume_text(resume_bytes)

        # Execute Career Agent workflow
        result = run_career_agent(
            student_id=current_user.id,
            resume_text=resume_text,
            career_goal=career_goal,
            target_role=target_role
        )

        return CareerAgentResponse(
            status="success",
            student_id=current_user.id,
            career_goal=career_goal,
            target_role=result["target_role"],
            resume_analysis=result["resume_analysis"],
            career_recommendations=result["career_recommendations"],
            skill_gap_analysis=result["skill_gap_analysis"],
            learning_roadmap=result["learning_roadmap"],
            final_response=result["final_response"]
        )

    except HTTPException:
        raise

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        error_message = str(e)

        if (
            "503" in error_message
            or "UNAVAILABLE" in error_message
            or "high demand" in error_message.lower()
            or "429" in error_message
            or "RESOURCE_EXHAUSTED" in error_message
        ):
            raise HTTPException(
                status_code=503,
                detail="Gemini AI service is temporarily unavailable or overloaded. Please try again later."
            )

        raise HTTPException(
            status_code=500,
            detail=f"Career Agent failed: {error_message}"
        )

    finally:
        await resume.close()
