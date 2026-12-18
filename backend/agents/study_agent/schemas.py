
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class AgentSubjectInput(BaseModel):
    subject_name: str = Field(
        min_length=1,
        max_length=150
    )

    difficulty: Literal["easy", "medium", "hard"]

    topics: list[str] = Field(min_length=1)


class StudyAgentRequest(BaseModel):
    user_query: str = Field(
        min_length=1,
        description="Student's request to the Study Agent"
    )

    pdf_text: str | None = Field(
        default=None,
        description="Study material for notes or quiz generation"
    )

    document_id: str | None = Field(
        default=None,
        description="ID of the uploaded PDF for RAG question answering"
    )

    number_of_questions: int = Field(
        default=5,
        ge=1,
        le=20
    )

    subjects: list[AgentSubjectInput] | None = Field(
        default=None,
        description="Subjects, difficulty levels and topics"
    )

    exam_date: date | None = Field(
        default=None,
        description="Date of the upcoming examination"
    )

    daily_available_hours: float | None = Field(
        default=None,
        ge=0.5,
        le=16,
        description="Available study hours per day"
    )

    subject_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
        description="Name of the subject studied"
    )

    topic_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="Name of the topic studied"
    )

    study_duration: float | None = Field(
        default=None,
        gt=0,
        le=1440,
        description="Study duration in minutes"
    )

    completion_status: Literal["in_progress", "completed"] = Field(
        default="in_progress",
        description="Completion status of the topic"
    )


class StudyAgentResponse(BaseModel):
    status: str
    student_id: int
    user_query: str
    detected_intent: str
    response: str

    # Evaluation Agent output
    evaluation: str

    # Number of automatic retries
    retry_count: int
