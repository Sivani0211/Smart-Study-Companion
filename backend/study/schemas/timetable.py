
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class SubjectInput(BaseModel):
    subject_name: str = Field(min_length=1)
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    topics: list[str] = Field(default_factory=list)


class StudyTimetableRequest(BaseModel):
    subjects: list[SubjectInput] = Field(default_factory=list)
    document_id: str | None = None
    exam_date: date
    daily_available_hours: float = Field(
        ge=0.5,
        le=16
    )

    @model_validator(mode="after")
    def validate_study_material(self):
        if not self.document_id and not self.subjects:
            raise ValueError(
                "Upload a PDF or provide at least one subject with topics."
            )

        if not self.document_id and not any(
            subject.topics for subject in self.subjects
        ):
            raise ValueError(
                "Please provide at least one study topic."
            )

        return self
