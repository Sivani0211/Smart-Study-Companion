
from pydantic import BaseModel


class SubjectAnalytics(BaseModel):
    subject_name: str
    total_study_minutes: float
    total_sessions: int
    completed_topics: int


class StudyAnalyticsResponse(BaseModel):
    student_id: int
    total_study_minutes: float
    total_study_sessions: int
    completed_topics: int
    subject_wise_analytics: list[SubjectAnalytics]
