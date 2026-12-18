
from pydantic import BaseModel, Field
from typing import Optional


class CareerAgentResponse(BaseModel):
    status: str
    student_id: int
    career_goal: Optional[str] = None
    target_role: Optional[str] = None
    resume_analysis: dict
    career_recommendations: dict
    skill_gap_analysis: dict
    learning_roadmap: dict
    final_response: str
