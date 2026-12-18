
from typing import TypedDict, Optional, Any


class CareerAgentState(TypedDict):
    # Student information
    student_id: int

    # Uploaded resume
    resume_text: str

    # Student's career goal
    career_goal: Optional[str]

    # Target job role
    target_role: Optional[str]

    # Agent processing results
    extracted_skills: Optional[list]
    resume_analysis: Optional[dict]
    career_recommendations: Optional[dict]
    skill_gap_analysis: Optional[dict]
    learning_roadmap: Optional[dict]

    # Final output
    final_response: Optional[str]
