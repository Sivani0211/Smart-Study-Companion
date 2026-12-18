
import json

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models.user import User

from agents.supervisor_agent.workflow import (
    run_supervisor_agent
)

from agents.career_agent.resume_processor import (
    extract_resume_text
)


router = APIRouter(
    prefix="/supervisor",
    tags=["Supervisor Agent"]
)


@router.post("/agent")
async def run_supervisor_api(
    user_query: str = Form(...),

    tool_input: str = Form("{}"),

    resume: UploadFile = File(None),

    career_goal: str = Form(None),
    target_role: str = Form(None),

    education_level: str = Form(None),
    stream: str = Form(None),
    academic_score: str = Form(None),
    preferred_course: str = Form(None),
    preferred_location: str = Form(None),
    budget: str = Form(None),

    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    resume_text = None

    try:

        try:
            parsed_tool_input = json.loads(tool_input)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=400,
                detail="tool_input must contain valid JSON."
            )

        if not isinstance(parsed_tool_input, dict):
            raise HTTPException(
                status_code=400,
                detail="tool_input must be a JSON object."
            )

        if resume is not None:

            if resume.content_type != "application/pdf":
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF resumes are supported."
                )

            resume_bytes = await resume.read()

            if len(resume_bytes) > 10 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="Resume file must not exceed 10 MB."
                )

            resume_text = extract_resume_text(resume_bytes)

        agent_input = {
            "user_query": user_query,
            "tool_input": parsed_tool_input,

            "resume_text": resume_text,
            "career_goal": career_goal,
            "target_role": target_role,

            "education_level": education_level,
            "stream": stream,
            "academic_score": academic_score,
            "preferred_course": preferred_course,
            "preferred_location": preferred_location,
            "budget": budget,

            "verified_colleges": []
        }

        result = run_supervisor_agent(
            student_id=current_user.id,
            user_query=user_query,
            agent_input=agent_input,
            db=db
        )

        return {
            "status": "success",
            "student_id": current_user.id,
            "user_query": user_query,
            "detected_intent": result["detected_intent"],
            "selected_agent": result["selected_agent"],
            "evaluation": result["evaluation"],
            "response": result["final_response"]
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
            detail=f"Supervisor Agent failed: {str(e)}"
        )

    finally:
        if resume is not None:
            await resume.close()
