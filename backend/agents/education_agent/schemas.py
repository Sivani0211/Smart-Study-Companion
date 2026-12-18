
from pydantic import BaseModel, Field
from typing import Optional


# ---------------------------------------
# EDUCATION AGENT REQUEST
# ---------------------------------------

class EducationAgentRequest(BaseModel):
    education_level: str = Field(min_length=1)
    stream: Optional[str] = None
    academic_score: Optional[str] = None
    preferred_course: Optional[str] = None
    preferred_location: Optional[str] = None
    budget: Optional[str] = None


# ---------------------------------------
# EDUCATION AGENT RESPONSE
# ---------------------------------------

class EducationAgentResponse(BaseModel):
    status: str
    student_id: int
    education_level: str
    final_response: str
    pathway_recommendations: dict
    course_recommendations: dict
    eligibility_guidance: dict
    college_recommendations: dict


# ---------------------------------------
# LIVE COLLEGE SEARCH REQUEST
# ---------------------------------------

class CollegeSearchRequest(BaseModel):
    category: Optional[str] = None
    course: Optional[str] = None
    branch: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    college_type: Optional[str] = None
    budget: Optional[str] = None
    entrance_exam: Optional[str] = None


# ---------------------------------------
# LIVE COLLEGE SEARCH RESPONSE
# ---------------------------------------

class CollegeSearchResponse(BaseModel):
    status: str
    search_query: str
    total_results: int
    colleges: list[dict]
    search_provider: Optional[str] = None
    message: Optional[str] = None
    ranking_source: Optional[str] = None
    ranking_year: Optional[int] = None
