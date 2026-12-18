
from pydantic import BaseModel, Field
from typing import Literal


class StudyProgressRequest(BaseModel):
    subject_name: str = Field(min_length=1, max_length=150)

    topic_name: str = Field(min_length=1, max_length=200)

    study_duration: float = Field(gt=0, le=1440)

    completion_status: Literal[
        "in_progress",
        "completed"
    ] = "in_progress"
