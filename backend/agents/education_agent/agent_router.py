
from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user
from models.user import User

from agents.education_agent.workflow import run_education_agent
from agents.education_agent.college_search import search_colleges

from agents.education_agent.schemas import (
    EducationAgentRequest,
    EducationAgentResponse,
    CollegeSearchRequest,
    CollegeSearchResponse
)


router = APIRouter(
    prefix="/education",
    tags=["College Enquiry Agent"]
)


# ---------------------------------------
# EXISTING EDUCATION AGENT API
# ---------------------------------------

@router.post(
    "/agent",
    response_model=EducationAgentResponse
)
def run_education_agent_api(
    request: EducationAgentRequest,
    current_user: User = Depends(get_current_user)
):

    try:
        result = run_education_agent(
            student_id=current_user.id,
            education_level=request.education_level,
            stream=request.stream,
            academic_score=request.academic_score,
            preferred_course=request.preferred_course,
            preferred_location=request.preferred_location,
            budget=request.budget,
            verified_colleges=[]
        )

        return EducationAgentResponse(
            status="success",
            student_id=current_user.id,
            education_level=request.education_level,
            final_response=result["final_response"],
            pathway_recommendations=result["pathway_recommendations"],
            course_recommendations=result["course_recommendations"],
            eligibility_guidance=result["eligibility_guidance"],
            college_recommendations=result["college_recommendations"]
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
            detail=f"Education Agent failed: {error_message}"
        )


# ---------------------------------------
# LIVE COLLEGE SEARCH API
# ---------------------------------------

@router.post(
    "/college-search",
    response_model=CollegeSearchResponse
)
def live_college_search_api(
    request: CollegeSearchRequest,
    current_user: User = Depends(get_current_user)
):

    try:
        result = search_colleges(
            category=request.category,
            course=request.course,
            branch=request.branch,
            state=request.state,
            district=request.district,
            college_type=request.college_type,
            budget=request.budget,
            entrance_exam=request.entrance_exam
        )

        return CollegeSearchResponse(**result)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except RuntimeError as e:
        raise HTTPException(
            status_code=503,
            detail=str(e)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during college search."
        )
