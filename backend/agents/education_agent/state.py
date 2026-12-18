
from typing import TypedDict, Optional


class EducationAgentState(TypedDict):
    # Student information
    student_id: int

    # Education background
    education_level: str
    stream: Optional[str]
    academic_score: Optional[str]

    # Student preferences
    preferred_course: Optional[str]
    preferred_location: Optional[str]
    budget: Optional[str]

    # Verified college information
    verified_colleges: Optional[list]

    # Agent processing results
    pathway_recommendations: Optional[dict]
    course_recommendations: Optional[dict]
    eligibility_guidance: Optional[dict]
    college_recommendations: Optional[dict]

    # Final response
    final_response: Optional[str]
